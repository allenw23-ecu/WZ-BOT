from datetime import datetime
import gspread

LOGFILE = ""
factions = []
gamemaps = []
matchTypes = []

class match:
    def __init__(self, factionarray, rparray, date, gamemap, gametype, clvl, atkers):
        self.facarr = factionarray
        self.rparr = rparray
        self.date = date
        self.gmap = gamemap
        self.gtype = gametype
        self.clvl = clvl
        self.atks = atkers

def loadContentLists():
    with open('content.txt', 'r') as f:
        section = 0
        for line in f:
            if line == "+++\n":
                section += 1
                print("Content File Setion:" + str(section) + " Loaded.")
            else:
                if section == 0:
                    print("faction +1")
                    factions.append(line.strip())
                if section == 1:
                    print("matchtype +1")
                    matchTypes.append(line.strip())
                if section == 2:
                    print("gamemap +1")
                    gamemaps.append(line.strip())
    print(str(factions))
    print(str(matchTypes))
    print(str(gamemaps))

def fail_log_init():
    filename = "fail_log_" + datetime.now().strftime("%Y%m%d-%H%M%S") + ".txt"
    return filename

def msgDecoderFail(msg, file,note):
    #write message to file
    with open(file, "a") as file:
        file.write(str(file) + "\n")
        file.write(note + "\n")
        file.write(msg.content + "\n\n\n")
    return

def msgDecoder(msg,file):
    from datetime import datetime

    print("decoding msg..")
    filename=file

    lines = msg.content.split('\n')

    # Setup
    matchtype = ""
    involvedfactions = []
    involvedfactions_rp = []
    date = ""
    gamemap = ""
    conflictlvl = 0
    atks = 0
    facCount = 0

    word = ""
    part = 0

    # Parse line 1
    print(lines[0])
    for char in (lines[0]+" "):
        word += char
        if char == ' ':
            print(word + ", part=" + str(part))
            if part == 0:
                for i in matchTypes:
                    if i == word.strip():
                        print("MATCH TYPE DETECTED")
                        matchtype = word.strip()
                        part = 1
                        word = ""
                        break
            elif part == 1:
                if word.strip() in ["started", "by", "and"]:
                    word = ""
                elif word.strip() == "against":
                    atks = facCount
                    word = ""
                elif word.strip() == "during":
                    part = 2
                    word = ""
                else:
                    for fac in factions:
                        if fac == word.strip().replace("-"," "):
                            print("FACTION DETECTED")
                            facname = str(word.strip().replace("-"," "))
                            involvedfactions.append(facname)
                            facCount += 1
                            word = ""
            elif part == 2:
                date = word.strip()
                if date != "":
                    print("DATE DETECTED " + date)
                word = ""
                part = 3
            elif part == 3:
                if word.strip() == "at":
                    word = ""
                    part = 4
            elif part == 4:
                for gms in gamemaps:
                    if gms == word.strip().replace(".", ""):
                        gamemap = word.strip().replace(".", "")
                        print("GAMEMAP DETECTED")
                        word = ""

    if matchtype == "" or date == "" or gamemap == "" or involvedfactions == []:
        print("FAIL 1")
        print("MATCHTYPE= " + matchtype)
        print("DATE= " + date)
        print("GAMEMAP= " + gamemap)
        print("INVOLVEDFACTIONS= " + str(involvedfactions))
        msgDecoderFail(msg, filename, "FAIL 1")
        return

    # Parse following lines
    for line in lines[1:]:
        # Conflict level
        if "Conflict level:" in line:
            print("CONFLICT LEVEL DETECTED")
            try:
                conflictlvl = int(line.strip().split(":")[-1])
            except:
                conflictlvl = 0

        # RP and suffered
        if "RP and suffered " in line:
            # initialize involvedfactions_rp array so its same size as involvedfactions
            for i in range(len(involvedfactions)):
                involvedfactions_rp += " "

            word2 = ""
            rpgain = 1
            invfac_arr_index = 0
            for char in line:
                word2 += char
                arrpos_confirmed = 0
                part2 = 0
                if char == " ":
                    print(word2)
                    if part2 == 0:
                        counter = 0
                        for i in involvedfactions:
                            if i == word2.strip().replace("-"," "):
                                arrpos_confirmed = counter
                                part2 = 1
                                word2 = ""
                            else:
                                print("|" + involvedfactions[counter] + "| != |" + word2 + "|")
                            counter += 1
                    if part2 == 1:
                        if word2 == "lost ":
                            rpgain = 0
                        part2 = 2
                        print("part2 == 1 ... word")
                        word2 = ""
                    if part2 == 2:
                        word2 = word2.strip()
                        if rpgain == 0:
                            word2 = "-" + word2
                        print("part2 == 2 ... word")
                        involvedfactions_rp[arrpos_confirmed] = word2
                        print("part2 == 3, added to rp array ... " + involvedfactions_rp[arrpos_confirmed])
                        word2 = ""
                        part2 = 3

    if conflictlvl == 0 or involvedfactions_rp == [] or involvedfactions_rp == [] or len(involvedfactions_rp) == len(involvedfactions):
        print("FAIL 2")
        print("CONFLICT LEVEL = " + str(conflictlvl))
        print("INVOLVEDFACTIONS = " + str(involvedfactions) + "| len =" + str(len(involvedfactions)))
        print("INVOLVEDFACTIONS_RP = " + str(involvedfactions_rp) + "| len =" + str(len(involvedfactions_rp)))
        msgDecoderFail(msg, filename,"FAIL2")
        return
    print("MSG DECODED")
    #print("INFO" + matchtype + " " + date + " " + gamemap + " " + involvedfactions + " " + involvedfactions_rp  + " " + conflictlvl + " " + atks)
    return match(involvedfactions, involvedfactions_rp, date, gamemap, matchtype, conflictlvl, atks)

def matchExport(match):
    gc = gspread.service_account(filename='mc-warzone-bot-spreadsheet-0ebb2db0c8a7.json')

    m = match
    if m is None:
        print("message failed to parse, skipping export")
        return
    print("Attempting to export... ")
    factionarray = m.facarr
    rparr = m.rparr
    date = m.date
    gamemap = m.gmap
    gametype = m.gtype
    clvl = m.clvl
    atks = m.atks

    export_arr = [date,gamemap,gametype,clvl]
    counter = 0
    for i in range(len(factionarray)):
        export_arr.append(factionarray[counter])
        export_arr.append(rparr[counter])
        if counter < atks:
            export_arr.append("atk")
        else:
            export_arr.append("def")
        counter += 1

    for sheet in gc.openall():
        print("Available Sheet:" + sheet.title)
    spreadsheet = gc.open('WZ RECORDS INFO')
    worksheet = spreadsheet.worksheet("Matches")
    worksheet.insert_row(export_arr)

    return

def recorder (msg,file):
    m = msgDecoder(msg,file)
    matchExport(m)

def recordTester(msg,file):
    m = msgDecoder(msg,file)
    print("\n\nRECORD TEST\n")
    print("Date: " + m.date + '\n')
    print("Map: " + m.gmap + '\n')
    print("Type: " + m.gtype + '\n')
    print("ConLVL: " + m.clvl + '\n')
    print("Atks: " + m.atks + '\n')
    print("InvFacs: " + m.facarr + '\n')
    print("RParr: " + m.rparr + '\n')


