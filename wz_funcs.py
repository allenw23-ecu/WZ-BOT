from datetime import datetime
import gspread

gc = gspread.service_account(filename='mc-warzone-bot-spreadsheet-0ebb2db0c8a7.json')

factions = []
gamemaps = []
matchTypes = []

class match:
    def __init__(self, factionarray, rparray, date, gamemap, gametype, clvl, atkers):
        facarr = factionarray
        rparr = rparray
        date = date
        gmap = gamemap
        gtype = gametype
        clvl = clvl
        atks = atkers

def record():
    print("record test")
    return "record test"

def addAsset():
    print("add asset test")
    return "add asset test"

def addFaction():
    print("add faction test")
    return "add faction test"

def addRP():
    print("add rp test")
    return "add rp test"

def rmvRP():
    print("remove rp test")
    return "remove rp test"

def setRP():
    print("set rp test")
    return "set rp test"

def msgDecoderFail(msg, file):
    #write message to file
    with open(file, "w") as file:
        file.write(msg + "\n\n")
    return

def msgDecoder(msg):
    #create fail log
    filename = "fail_log_"+datetime.now().strftime("%Y%m%d-%H%M%S")+".txt"
    with open(filename, "w") as file:
        filemsg = filename + "\n"
        file.write(filemsg)

    #split msg into lines
    lines = msg.split('\n')

    # analyse line 1 for involved factions and other info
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
    for char in lines[0]:
        word += char
        if char == ' ':
            if part == 0:
                for mt in matchTypes:
                    if mt == word + " ":
                        matchtype = word
                        part = 1
                        word = ""
            if part == 1:
                if word == "started by " or "and ":
                    word = ""
                elif word == "against ":
                    atks = facCount
                    word = ""
                elif word == "during ":
                    word = ""
                    part = 2
                else:
                    for fac in factions:
                        if fac == word + " ":
                            involvedfactions.append(word)
                            word = ""
                            facCount += 1
            if part == 2:
                date = word
                word = ""
                part = 3
            if part == 3:
                if word == "at ":
                    word = ""
                    part = 4
            if part == 4:
                for gms in gamemaps:
                    if gms == word + ".":
                        gamemap = word

    #error checking lol
    if matchtype == "" or date == "" or gamemap == "" or involvedfactions == []:
        msgDecoderFail(msg,filename)
        return

    # code for following lines
    # look for "RP and suffered"
    for line in lines[1:]:

        # parse conflict level line in record
        if "Conflict level:" in line:
            tempcl = ""
            spcount = 0
            for char in reversed(line):
                if spcount == 0:
                    tempcl += char
                    if char == " ":
                        spcount = 1
            conflictlvl = reversed(tempcl)

        # parse RP gain/loss line in record
        if "RP and suffered:" in line:
            # initialize involvedfactions_rp array so its same size as involvedfactions
            for involvedfactions.len in involvedfactions_rp:
                involvedfactions.append(0)

            word2 = ""
            rpgain = 1
            invfac_arr_index = 0
            for char in line:
                word2 += char
                arrpos = 0
                arrpos_confirmed = 0
                part2 = 0
                if char == " ":
                    if part2 == 0:
                        for involvedfactions.len in involvedfactions:
                            if involvedfactions[arrpos] == word + " ":
                                arrpos_confirmed = arrpos
                                part2 = 1
                                word2 = ""
                            arrpos += 1
                    if part2 == 1:
                        if word2 == "lost ":
                            rpgain = 0
                        part2 = 2
                        word = ""
                    if part2 == 2:
                        word = word.replace(" ", "")
                        if rpgain == 0:
                            word = "-" + word
                        involvedfactions_rp[arrpos_confirmed] = word
                        word = ""
                        part2 = 3
                    # go here to add casualty count
    # error handling 2 lol
    if conflictlvl == 0 or part2 != 3:
        msgDecoderFail(msg,filename)

    print(matchtype, date, gamemap, involvedfactions, involvedfactions_rp, conflictlvl, atks)
    tempmatch = match(involvedfactions,involvedfactions_rp,date,gamemap,matchtype,conflictlvl, atks)
    # perhaps take all those outputs and make a gamematch class
    # then return that class
    # then process that class data as need to export wherever
    return tempmatch

def matchExport(match):
    factionarray = match.factionarray
    rparr = match.rparray
    date = match.date
    gamemap = match.gamemap
    gametype = match.gametype
    clvl = match.clvl
    atks = match.atks

    export_arr = [date,gamemap,gametype,clvl]
    counter = 0
    for factionarray.len in factionarray:
        export_arr.append(factionarray[counter])
        export_arr.append(rparr[counter])
        if counter < atks:
            export_arr.append("atk")
        else:
            export_arr.append("def")
        counter += 1

    spreadsheet = gc.open("WZ RECORDS INFO")
    worksheet = spreadsheet.worksheet("Matches")
    worksheet.insert_row(export_arr)

    return


