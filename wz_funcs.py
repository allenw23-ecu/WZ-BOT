from datetime import datetime
import gspread

LOGFILE = ""
factions = []
gamemaps = []
matchTypes = []
MCOUNT = 0

class match:
    def __init__(self,matchID, factionarray, rparray, date, gamemap, gametype, clvl, atkers, player_death_arr, unit_death_arr,supply,ships):
        self.matchID = matchID
        self.facarr = factionarray
        self.rparr = rparray
        self.date = date
        self.gmap = gamemap
        self.gtype = gametype
        self.clvl = clvl
        self.atks = atkers
        self.player_death_arr = player_death_arr
        self.unit_death_arr = unit_death_arr
        self.supply = supply
        self.ships = ships

class capship:
    def __init__(self,matchID,faction_arr_pos,name,status):
        self.matchID = matchID
        self.faction_arr_pos = faction_arr_pos
        self.name = name
        self.status = status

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

def faction_detector(involvedfactions, line):
    invF = involvedfactions
    n = line
    pos = -1

    word = ""
    for char in n:
        if char == " ":
            counter = 0
            for i in invF:
                if word.strip().replace("-"," ") == i:
                    pos = counter
                    return pos
                else:
                    counter += 1
    if pos == -1:
        print("Error: Faction Not Detected")
        return -1

def detect_capship_name(line):
    #s earch line for name in format "(name.)"
    # return "name"
    in_para = False
    name_holder = ""
    for char in line:
        if char == "(":
            in_para = True
        if char == ")":
            in_para = False
        else:
            name_holder += char
    name_holder = name_holder.strip().replace(".","")
    print("capship name: " + name_holder)
    return name_holder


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

def msgDecoder(msg, file):
    from datetime import datetime

    print("decoding msg..")
    filename=file

    lines = msg.content.split('\n')

    # Setup
    global MCOUNT
    matchID = MCOUNT
    MCOUNT += 1
    matchtype = ""
    involvedfactions = []
    involvedfactions_rp = []
    inv_fac_p_death = []
    inv_fac_u_death = []
    supply = []
    capships = []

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
    #error checking
    if matchtype == "" or date == "" or gamemap == "" or involvedfactions == []:
        print("FAIL 1")
        print("MATCHTYPE= " + matchtype)
        print("DATE= " + date)
        print("GAMEMAP= " + gamemap)
        print("INVOLVEDFACTIONS= " + str(involvedfactions))
        msgDecoderFail(msg, filename, "FAIL 1")
        return

    # Parse lines after initial
    # initialize arrays
    init_count = 0
    for i in involvedfactions:
        supply[init_count] = 0
        inv_fac_p_death[init_count] = 0
        inv_fac_u_death[init_count] = 0
        involvedfactions_rp[init_count] = 0

        init_count += 1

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
            part2 = 0
            arrpos_confirmed = 0
            for char in line:
                word2 += char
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
                    elif part2 == 1:
                        if word2.strip() == "lost":
                            rpgain = 0
                        part2 = 2
                        print("part2 == 1 ... " + word)
                        word2 = ""
                    elif part2 == 2:
                        word2 = word2.strip()
                        if rpgain == 0:
                            word2 = "-" + word2
                        print("part2 == 2 ... " + word)
                        involvedfactions_rp[arrpos_confirmed] = word2
                        print("part2 == 3, added to rp array ... " + str(involvedfactions_rp[arrpos_confirmed]))
                        word2 = ""
                        part2 = 3
                    elif part2 == 3:
                        if word2.strip() == "RP and suffered":
                            word2 = ""
                            part2 = 4
                    elif part2 == 4:
                        #player casualties
                        if "suffered no casualties" in line:
                            word2 = "0"
                        inv_fac_p_death[arrpos_confirmed] = word2.strip()
                        word2 = ""
                        part2 = 5
                    elif part2 == 5:
                        #unit casualties
                        if "suffered no casualties" in line:
                            word2 = "0"
                        if word2[0] == '(':
                            word2 = word2.replace("(", "")
                            word2 = word2.replace(")", "")
                            print("Unit casualty:" + word2)
                            inv_fac_u_death[arrpos_confirmed] = word2
                            word2 = ""
                            part2 = 6
                        else:
                            inv_fac_p_death[arrpos_confirmed] = 0
                            word2 = ""
                            print("No Unit Casualties")
                            part2 = 6

        #supply drop and capshit handling
        # supply drop handling
        # 1 supply drop
        if "deployed a Supply Drop" in line:
            pos = faction_detector(involvedfactions,line)
            supply[pos] = 1
        # >1 supply drop
        if "deployed two Supply Drops" in line:
            pos = faction_detector(involvedfactions, line)
            supply[pos] = 2
        if "deployed" and "Supply Drops" in line:
            pos = faction_detector(involvedfactions, line)
            fac = involvedfactions[pos]
            temp_line = line
            temp_line = temp_line.replace(fac,"").strip().replace("deployed","").strip()
            temp_word = ""
            for char in temp_line:
                if char == " ":
                    print("supply drop number: " + temp_word)
                    supply[pos] = temp_word
                    break
                temp_word += char

        # capship handling
        if "deployed a Capitol Ship" in line:
            pos = faction_detector(involvedfactions, line)
            status = "survived"
            name = detect_capship_name(line)
            temp_ship = capship(matchID,pos,name,status)
            capships += temp_ship

        if "deployed and lost a Capitol Ship" in line:
            pos = faction_detector(involvedfactions, line)
            status = "destroyed"
            name = detect_capship_name(line)
            temp_ship = capship(matchID, pos, name, status)
            capships += temp_ship

        # *** Secondary Alignment Handling here ***
        # Elegance
        if "Elegance" in line:
            print("test")

        # Determination
        if "determination" in line:
            print("test")

        # Cruelty
        if "Cruelty" in line:
            print("test")

        # Justice
        if "Justice" in line:
            print("test")

        # Order
        if "Order of Valencia" in line:
            print("test")

        # Desperation
        if "Desperation" in line:
            print("test")

        # Interventionism
        if "intervened" in line:
            print("test")

        # Cooperation - No MSG in record
        #if "" in line:
            #print("test")

        # Commitment
        if "due to overcommitment" in line:
            print("test")

        # Pride
        if "due to their Pride" in line:
            print("test")

        # Vengence
        if "due to their rivalry with" in line:
            print("test")

        # Unbound - never before used
        #if "" in line:
            #print("test")

        # Enlightenment
        if "their Enlightenment" in line:
            print("test")

        # Scavenging
        if "scavenged enough items" in line:
            print("test")

        # Profiteering
        if "Profiteering" in line:
            print("test")

        # Red Lightning - no msg yet
        #if "" in line:
            #print("test")

        # Unstable Equilibrium - no msg yet
        #if "" in line:
            #print("test")

        # Storm Clouds (are all capship deployments in the record?
        if "Storm Clouds" in line:
            print("test")


    if conflictlvl == 0 or involvedfactions_rp == [] or involvedfactions_rp == [] or len(involvedfactions_rp) == len(involvedfactions):
        print("FAIL 2")
        print("CONFLICT LEVEL = " + str(conflictlvl))
        print("INVOLVEDFACTIONS = " + str(involvedfactions) + "| len =" + str(len(involvedfactions)))
        print("INVOLVEDFACTIONS_RP = " + str(involvedfactions_rp) + "| len =" + str(len(involvedfactions_rp)))
        msgDecoderFail(msg, filename,"FAIL2")
        return
    print("MSG DECODED")
    #print("INFO" + matchtype + " " + date + " " + gamemap + " " + involvedfactions + " " + involvedfactions_rp  + " " + conflictlvl + " " + atks)


    return match(matchID,involvedfactions, involvedfactions_rp, date, gamemap, matchtype, conflictlvl, atks,inv_fac_p_death,inv_fac_u_death, supply,capships)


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
    print("MatchID: " + m.matchID)
    print("Date: " + m.date)
    print("Map: " + m.gmap)
    print("Type: " + m.gtype)
    print("ConLVL: " + str(m.clvl))
    print("Atks: " + str(m.atks))
    print("InvFacs: " + str(m.facarr))
    print("RParr: " + str(m.rparr))
    print("Deaths: " + str(m.player_death_arr))
    print("units: " + str(m.unit_death_arr))
    print("supply:" + str(m.supply))


