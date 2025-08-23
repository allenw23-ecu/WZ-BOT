import zoneinfo
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import gspread

LOGFILE = ""
factions = []
gamemaps = []
matchTypes = []
MCOUNT = 0

class match:
    def __init__(self,matchID, factionarray, rparray, date, gamemap, gametype, clvl, atkers, player_death_arr, unit_death_arr,supply,ships,procs,tact):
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
        self.procs = procs
        self.tact = tact

class capship:
    def __init__(self,matchID,faction_arr_pos,name,status):
        self.matchID = matchID
        self.faction_arr_pos = faction_arr_pos
        self.name = name
        self.status = status

class sec_proc:
    def __init__(self,matchID,title,faction,points,additionalInfo):
        self.matchID = matchID
        self.title = title
        self.faction = faction
        self.points = points
        self.additionalInfo = additionalInfo

class tactician_instance:
    def __init__(self,matchID,fac,status):
        self.matchID = matchID
        self.status = status
        self.fac = fac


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

def print_sec_proc(sec_proc):
    s = sec_proc
    print(s.matchID)
    print(s.title)
    print(s.faction)
    print(s.points)
    print(s.additionalInfo)

def print_capship(capship_obj):
    cs = capship_obj
    text = "CAPSHIP = "
    text += cs.matchID + ", "
    text += cs.title + ", "
    text += cs.faction + ", "
    text += cs.points + ", "
    text += cs.additionalInfo

def date_saver_shit(message):
    print("DATE SAVER ATTEMPT...")

    created_at_utc = message.created_at
    if created_at_utc.tzinfo is None:
        created_at_utc = created_at_utc.replace(tzinfo=timezone.utc)

    d = created_at_utc.astimezone(ZoneInfo("America/Los_Angeles")).strftime("%m/%d/%Y")
    print("DATE SAVER FOUND: " + d)
    return d

def date_saver(message):
    print("DATE SAVER ATTEMPT...")
    try:
        d = message.created_at.astimezone(zoneinfo.ZoneInfo("America/Los_Angeles"))
    except Exception as e:
        print(e)
    d = d.strftime("%m/%d/%Y")
    print("DATE SAVER FOUND: " + d)
    return d

def faction_detector(involvedfactions, line):
    invF = involvedfactions
    n = line
    pos = -1

    word = ""
    for char in n:
        word += char
        if char == " ":
            counter = 0
            for i in invF:
                if "Halla" in line and "Invisible Kingdom" not in line:
                    # fix for when vanilla just writes Halla in records instead of the full name
                    word = "Invisible Kingdom Halla"

                print("|" + i + "| checking if = to |" + word.strip().replace("_", "") + "|" )
                if word.strip().replace("-"," ").replace(",","") == i:
                    pos = counter
                    return pos
                else:
                    counter += 1
    if pos == -1:
        print("Error: Faction Not Detected --- " + line)

        return -1

def faction_detector_all(line):
    invF = factions
    n = line
    pos = -1

    word = ""
    for char in n:
        if char == " ":
            if "Halla" in line and "Invisible Kingdom" not in line:
                # fix for when vanilla just writes Halla in records instead of the full name
                word = "Invisible Kingdom Halla"
            counter = 0
            for i in invF:
                if word.strip().replace("-", " ") == i:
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
    if "(" not in line:
        name_holder = "Unknown"
    else:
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
    filename = "Z-LOGS/fail_log_" + datetime.now().strftime("%Y%m%d-%H%M%S") + ".txt"
    return filename

def msgDecoderFail(msg, file,note):
    #write message to file
    with open(file, "a") as file:
        file.write(str(file) + "\n")
        file.write(note + "\n")
        file.write(msg.content + "\n\n\n")
    return

def msgDecoder(msg, file):

    print("\n\n\ndecoding msg..")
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
    sec_procs = []
    tacts = []


    date = ""
    gamemap = ""
    conflictlvl = 0
    atks = 0
    facCount = 0

    word = ""
    part = 0

    # Parse line 1
    lines[0] += "* * "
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
                elif word.strip() == "during" or word.strip() == "on" or word.strip() == "between":
                    part = 2
                    word = ""
                elif word.strip() == "at":
                    print("check1")
                    part = 2
                elif word.strip() == "in":
                    # error handling for a specific pair of old as records with unclear date and "in between" phrasing
                    word = ""
                else:
                    for fac in factions:
                        if word.strip() == "Halla":
                            #Halla inconsistency fix again
                            word = "Invisible Kingdom Halla"
                        if fac == word.strip().replace("-"," "):
                            print("FACTION DETECTED")
                            facname = str(word.strip().replace("-"," "))
                            involvedfactions.append(facname)
                            facCount += 1
                            word = ""
            elif part == 2:
                print("check2 .. |" + word + "|")
                date = word.strip()
                print("date: " + date)
                if "at" in date:
                    print("check3")
                    date = date_saver(msg)
                    part = 3
                if date != "":
                    print("DATE DETECTED " + date)
                if "." in date:
                    date = date.replace(".","")
                    gamemap = "Unknown"
                    word = ""
                    part = 5
                    print("GAMEMAP DETECTED AS UNKNOWN")
                else:
                    if part != 3:
                        word = ""
                        part = 3
            elif part == 3:
                print("check4 .. |" + word + "|")
                if word.strip() == "at":
                    word = ""
                    part = 4
                elif word.strip() == "in":
                    word = ""
                    part = 4
                elif word.startswith("at "):
                    # appending to lines[0] so the loop executes +1 times
                    # this is to handle an issue where date-less records run out of words
                    # before processing is complete
                    part = 4

            elif part == 4:
                word = word.replace("* ","")
                for gms in gamemaps:
                    if word.strip().replace(".","") == "Halla Outlands":
                        word = "Halla Outskirts"
                        #fix for map name change
                    if word.strip().replace(".","") == "dd":
                        print("GAMEMAP DETECTED AS UNKNOWN (dd)")
                        gamemap = "Unknown"
                        part = 5
                        word = ""
                    elif gms == word.replace(".", "").replace("at ","").strip().replace("Gre","Great "):
                        gamemap = word.replace(".", "").replace("at ","").strip().replace("Gre","Great ")
                        print("GAMEMAP DETECTED")
                        word = ""
                        part = 5
    #error checking
    print("FAIL 1 TEST ATTEMPT")
    if matchtype == "" or date == "" or gamemap == "" or involvedfactions == []:
        print("FAIL 1")
        print("MATCHTYPE= " + matchtype)
        print("DATE= " + date)
        print("GAMEMAP= " + gamemap)
        print("INVOLVEDFACTIONS= " + str(involvedfactions))
        msgDecoderFail(msg, filename, "FAIL 1")
        return
    print("FAIL 1 TEST PASSED")

    # Parse lines after initial
    # initialize arrays
    print("INIT INV FAC ARRAY ATTEMPT")
    init_count = len(involvedfactions)

    supply = [0]*init_count
    inv_fac_p_death = [0]*init_count
    inv_fac_u_death = [0]*init_count
    involvedfactions_rp = [0]*init_count
    print("INIT INV FAC ARRAY PASSED")

    # initialize involvedfactions_rp array so its same size as involvedfactions
    for i in range(len(involvedfactions)):
        involvedfactions_rp += " "
    print("...rp array init")

    for line in lines[1:]:
        # Conflict level
        print("checking clvl..")
        if "Conflict level:" in line:
            print("CONFLICT LEVEL DETECTED")
            try:
                conflictlvl = int(line.replace("Conflict level:","").strip())
            except:
                conflictlvl = 0

        # RP and suffered
        if "RP and suffered " in line:
            print("RP and SUFFERING DETECTED")
            print(line)

            word2 = ""
            rpgain = 1
            invfac_arr_index = 0
            part2 = 0
            arrpos_confirmed = 0
            for char in line:
                word2 += char
                if char == " ":
                    print(word2)
                    # read faction name for line
                    if part2 == 0:
                        word2 = word2.replace("-"," ")
                        if word2 in factions and word2 not in involvedfactions:
                            # this is to handle that one time raizao profiteered an asset
                            # for someone, and the asset survived, but it spawned mobs
                            # and the mobs died, so the mob deaths were marked in records
                            print("fake faction")
                            part2 = 6
                        else:
                            counter = 0
                            for i in involvedfactions:
                                if i == word2.strip():
                                    arrpos_confirmed = counter
                                    part2 = 1
                                    word2 = ""
                                else:
                                    print("|" + involvedfactions[counter] + "| != |" + word2 + "|")
                                counter += 1
                    # determine RP change
                    elif part2 == 1:
                        print("..faction detected, checking loss/gain")
                        if word2.strip() == "lost":
                            rpgain = 0
                        part2 = 2
                        print("part2 == 1 ... " + word2)
                        word2 = ""
                    elif part2 == 2:
                        print("...loss/gain detected, checking value")
                        word2 = word2.strip()
                        if word2 == "no":
                            word2 = "0"
                            rpgain = 1
                        if rpgain == 0:
                            word2 = "-" + word2
                        print("part2 == 2 ... " + word2)
                        involvedfactions_rp[arrpos_confirmed] = word2
                        print("part2 == 3, added to rp array ... " + str(involvedfactions_rp[arrpos_confirmed]))
                        word2 = ""
                        part2 = 3
                    # determine casualties
                    elif part2 == 3:
                        print("...RP value detected, cleansing data")
                        if word2.strip() == "RP and suffered":
                            word2 = ""
                            part2 = 4
                    elif part2 == 4:
                        print("...data cleansed, detecting player deaths")
                        #player casualties
                        if "suffered no casualties" in line:
                            word2 = "0"
                        inv_fac_p_death[arrpos_confirmed] = word2.strip()
                        word2 = ""
                        part2 = 5
                    elif part2 == 5:
                        print("...player deaths detected, detecting unit deaths")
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
                    elif part2 == 6:
                        print("'rp and suffering' decipher complete ")

        #supply drop and capshit handling
        # supply drop handling
        # uses full 'faction' array to account for 'cooperation' secondary alignment
        # initialize supply array
        sup_init_counter = len(factions)
        supply = [0]*sup_init_counter
        print("supply array init successful")

        # 1 supply drop
        if "deployed a Supply Drop" in line:
            pos = faction_detector_all(line)
            supply[pos] = 1
        # >1 supply drop
        elif "deployed two Supply Drops" in line:
            pos = faction_detector_all(line)
            supply[pos] = 2
        elif "deployed" and "Supply Drops" in line:
            pos = faction_detector_all(line)
            fac = factions[pos]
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

        elif "deployed and lost a Capitol Ship" in line:
            pos = faction_detector(involvedfactions, line)
            status = "destroyed"
            name = detect_capship_name(line)
            temp_ship = capship(matchID, pos, name, status)
            capships += temp_ship

        # tactician and draft handling ***
        # tactitian
        if "Tactician" in line:
            pos = faction_detector(involvedfactions, line)
            temp_tact2 = tactician_instance(matchID, involvedfactions[pos], "NULL")
            if "lost a Tactician" in line:
                temp_tact = tactician_instance(matchID,involvedfactions[pos], "Lost")
            elif "a Tactician" in line:
                temp_tact = tactician_instance(matchID,involvedfactions[pos], "Survived")
            elif "two Tacticians" in line:
                if "losing one" in line or "lost one" in line:
                    temp_tact=tactician_instance(matchID,involvedfactions[pos], "Lost")
                    temp_tact2=tactician_instance(matchID,involvedfactions[pos], "Survived")
                elif "lost two" in line:
                    temp_tact = tactician_instance(matchID, involvedfactions[pos], "Lost")
                    temp_tact2 = tactician_instance(matchID, involvedfactions[pos], "Lost")
                else:
                    temp_tact = tactician_instance(matchID, involvedfactions[pos], "Survived")
                    temp_tact2 = tactician_instance(matchID, involvedfactions[pos], "Survived")
            else:
                print("Unable to parse Tactician Line: " + line)
                temp_tact =tactician_instance(matchID,involvedfactions[pos], "ERROR!!!(tact)")
            #add to tact array
            tacts.append(temp_tact)
            if temp_tact2.status != "NULL":
                tacts.append(temp_tact2)

        # drafting
        if 'drafted' in line:
            pos = faction_detector(involvedfactions, line)
            temp_tact2 = tactician_instance(matchID, involvedfactions[pos], "NULL")
            if "drafted an" in line:
                temp_tact = tactician_instance(matchID, involvedfactions[pos], "Draft")
            elif "drafted two" in line:
                temp_tact = tactician_instance(matchID, involvedfactions[pos], "Draft")
                temp_tact2 = tactician_instance(matchID, involvedfactions[pos], "Draft")
            else:
                print("Unable to parse Tactician Line: " + line)
                temp_tact = tactician_instance(matchID, involvedfactions[pos], "ERROR!!!(draft)")
            # add to tact array
            tacts.append(temp_tact)
            if temp_tact2.status != "NULL":
                tacts.append(temp_tact2)




        # *** Secondary Alignment Handling here ***
        # creates a sec_proc object, then adds to the sec_procs array
        # Elegance
        if "Elegance" in line:
            pos = faction_detector(involvedfactions, line)
            temp_sec = sec_proc(matchID,"Elegance",involvedfactions[pos],"1","None")
            sec_procs.append(temp_sec)
            print_sec_proc(temp_sec)

        # Determination
        if "determination" in line:
            temp_line = line.replace("Through sheer determination, ","")
            pos = faction_detector(involvedfactions, temp_line)
            temp_sec = sec_proc(matchID,"Determination",involvedfactions[pos],"1","None")
            sec_procs.append(temp_sec)
            print_sec_proc(temp_sec)

        # Cruelty
        if "Cruelty" in line:
            temp_line = line.replace("Due to the Cruelty of ","")
            pos = faction_detector(involvedfactions, temp_line)
            if "Power." in line:
                temp_sec = sec_proc(matchID,"Cruelty",involvedfactions[pos],"1","None")
            else:
                temp_line = temp_line.replace(involvedfactions[pos],"").replace(", they stole and additional point of Relative Power from ","").replace(".","").strip()
                pos2 = faction_detector(involvedfactions, temp_line)
                temp_sec = sec_proc(matchID,"Cruelty",involvedfactions[pos2],"1",involvedfactions[pos2])
            sec_procs.append(temp_sec)
            print_sec_proc(temp_sec)

        # Justice
        if "Justice" in line:
            temp_line = line.replace("In an act of Justice, ","")
            pos = faction_detector(involvedfactions, temp_line)
            temp_line = temp_line.replace(involvedfactions[pos],"").replace("stole an additional point of Relative Power from ","").replace(".","").strip()
            pos2 = faction_detector(involvedfactions, temp_line)
            temp_sec = sec_proc(matchID,"Justice",involvedfactions[pos],"1",involvedfactions[pos2])
            sec_procs.append(temp_sec)
            print_sec_proc(temp_sec)

        # Order
        if "Order of Valencia" in line:
            temp_line = line.replace("By defeating ","")
            pos2 = faction_detector(involvedfactions, temp_line)
            temp_line = temp_line.replace(involvedfactions[pos2],"").replace(",","").strip()
            pos = faction_detector(involvedfactions, temp_line)
            if "gained one less" in line:
                temp_sec = sec_proc(matchID,"Order",involvedfactions[pos],"-1",involvedfactions[pos2])
            else:
                temp_sec = sec_proc(matchID,"Order",involvedfactions[pos],"1",involvedfactions[pos2])
            print("order - temp_sec made")
            sec_procs.append(temp_sec)
            print_sec_proc(temp_sec)


        # Desperation
        if "Desperation" in line:
            pos = faction_detector(involvedfactions, line)
            temp_sec = sec_proc(matchID,"Desperation",involvedfactions[pos],"-1","None")
            sec_procs.append(temp_sec)
            print_sec_proc(temp_sec)

        # Interventionism
        if "intervened" in line:
            pos = faction_detector(involvedfactions, line)
            temp_sec = sec_proc(matchID, "Intervention", involvedfactions[pos], "0", "None")
            sec_procs.append(temp_sec)
            print_sec_proc(temp_sec)


        # Cooperation - No MSG in record
        #if "" in line:
            #print("test")

        # Commitment
        if "due to overcommitment" in line:
            pos = faction_detector(involvedfactions, line)
            temp_sec = sec_proc(matchID, "Commitment", involvedfactions[pos], "-1", "None")
            sec_procs.append(temp_sec)
            print_sec_proc(temp_sec)

        # Pride
        if "due to their Pride" in line:
            pos = faction_detector(involvedfactions, line)
            if "lost an additional point of Relative Power due to their pride" in line:
                temp_sec = sec_proc(matchID,"Pride",involvedfactions[pos],"-1", "None")
            else:
                temp_sec = sec_proc(matchID,"Pride",involvedfactions[pos],"1", "None")
            sec_procs.append(temp_sec)
            print_sec_proc(temp_sec)

        # Vengence
        if "due to their rivalry with" in line:
            pos = faction_detector(involvedfactions, line)
            temp_line = line
            temp_line = temp_line.replace(involvedfactions[pos],"").replace("gained 1 RP due to their rivalry with","").strip()
            pos2 = faction_detector(involvedfactions, temp_line)
            temp_sec = sec_proc(matchID,"Vengeance",involvedfactions[pos],"-1", involvedfactions[pos2])
            sec_procs.append(temp_sec)
            print_sec_proc(temp_sec)

        # Unbound - never before used
        #if "" in line:
            #print("test")

        # Enlightenment
        if "their Enlightenment" in line:
            pos = faction_detector(involvedfactions, line)
            temp_sec = sec_proc(matchID, "Enlightenment", involvedfactions[pos], "1", "None")
            sec_procs.append(temp_sec)
            print_sec_proc(temp_sec)

        # Scavenging
        if "scavenged enough items" in line:
            pos = faction_detector(involvedfactions, line)
            temp_sec = sec_proc(matchID, "Scavenging", involvedfactions[pos], "1", "None")
            sec_procs.append(temp_sec)
            print_sec_proc(temp_sec)

        # Profiteering
        if "Profiteering" in line:
            # profiteering is different from all the others in this list
            # by definition, involves a faction not in involvedfactions
            print("test")
            temp_line = line
            temp_line = temp_line.replace("Through Profiteering,","")
            pos_all = faction_detector_all(line)
            temp_line = temp_line.replace(factions[pos_all],"").replace("stole a point of Relative Power from","").replace(".","").strip()
            pos2 = faction_detector(involvedfactions,temp_line)
            temp_sec = sec_proc(matchID,"Profiteering",factions[pos_all],"1", involvedfactions[pos2])
            sec_procs.append(temp_sec)
            print_sec_proc(temp_sec)


        # Red Lightning - no msg yet
        #if "" in line:
            #print("test")

        # Unstable Equilibrium - no msg yet
        #if "" in line:
            #print("test")

        # Storm Clouds (are all capship deployments in the record?)
        if "Storm Clouds" in line:
            print(" storm cloud, noted")


    if conflictlvl == 0 or involvedfactions_rp == [] or involvedfactions_rp == []:
        print("FAIL 2")
        print("CONFLICT LEVEL = " + str(conflictlvl))
        print("INVOLVEDFACTIONS = " + str(involvedfactions) + "| len =" + str(len(involvedfactions)))
        print("INVOLVEDFACTIONS_RP = " + str(involvedfactions_rp) + "| len =" + str(len(involvedfactions_rp)))
        msgDecoderFail(msg, filename,"FAIL2")
        return


    print("MSG DECODED")
    #print("INFO" + matchtype + " " + date + " " + gamemap + " " + involvedfactions + " " + involvedfactions_rp  + " " + conflictlvl + " " + atks)


    m = match(matchID,involvedfactions, involvedfactions_rp, date, gamemap, matchtype, conflictlvl, atks,inv_fac_p_death,inv_fac_u_death, supply,capships,sec_procs,tacts)
    return m

def matchExport(match):
    gc = gspread.service_account(filename='mc-warzone-bot-spreadsheet-0ebb2db0c8a7.json')

    m = match
    if m is None:
        print("message failed to parse, skipping export")
        return
    print("Attempting to export... ")
    # match object contents
    # matchID, factionarray, rparray, date, gamemap, gametype, clvl, atkers, player_death_arr, unit_death_arr,supply,ships,procs
    mID = m.matchID
    factionarray = m.facarr
    rparr = m.rparr
    date = m.date
    gamemap = m.gmap
    gametype = m.gtype
    clvl = m.clvl
    atks = m.atks
    pda = m.player_death_arr
    uda = m.unit_death_arr
    sup = m.supply
    ship = m.ships
    procs = m.procs
    tacts = m.tacts

    export_arr = [mID,date,gamemap,gametype,clvl]
    counter = 0
    for i in range(len(factionarray)):
        export_arr.append(factionarray[counter])
        export_arr.append(rparr[counter])
        export_arr.append(pda[counter])
        export_arr.append(uda[counter])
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

    # supply drops sheet export
    if sup != []:
        worksheet = spreadsheet.worksheet("Supply Drops")
        j = 0
        for i in sup:
            export_arr2 = [j]
            export_arr2.append(m.matchID)
            export_arr2.append(factions[sup[counter]])
            worksheet.insert_row(export_arr2)
            j += 1

    # cap ship sheet export
    # cap ship components = matchID,faction_arr_pos,name,status
    if ship != []:
        worksheet = spreadsheet.worksheet("Capitol Ship")
        j = 0
        for i in ship:
            export_arr3 = []
            sh = ship[j]
            export_arr3.append(sh.mactchId)
            export_arr3.append(factionarray[sh.faction])
            export_arr3.append(sh.name)
            export_arr3.append(sh.status)
            worksheet.insert_row(export_arr3)
            j += 1

    # secondary alignment procs export
    # secproc components = matchID,title,faction,points,additionalInfo
    if procs != []:
        worksheet = spreadsheet.worksheet("Sec-alignment Procs")
        j = 0
        for i in procs:
            export_arr4 = []
            p = procs[j]
            export_arr4.append(p.matchID)
            export_arr4.append(p.faction)
            export_arr4.append(p.title)
            export_arr4.append(p.points)
            export_arr4.append(p.additionalInfo)
            worksheet.insert_row(export_arr4)
            j += 1

    # tact instances export
    if tacts != []:
        worksheet = spreadsheet.worksheet("Tact & Draft")
        j = 0
        for i in tacts:
            export_arr5 = []
            t = tacts[j]
            export_arr5.append(t.matchID)
            export_arr5.append(t.faction)
            export_arr5.append(t.status)
            j += 1

    return

def recorder (msg, file):
    m = msgDecoder(msg,file)
    matchExport(m)

def recordTester(msg, file):
    m = msgDecoder(msg, file)
    print("\n\n*****\n\nRECORD TEST\n")
    print("MatchID: " + str(m.matchID))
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

    # print capships
    counter = 0
    for i in m.ships:
        print_capship(m.ships[counter])
        counter += 1

    # print secondary procs
    counter = 0
    for i in m.procs:
        print_sec_proc(m.procs[counter])
        counter += 1

    #print tact


    print("\n\n\n")





