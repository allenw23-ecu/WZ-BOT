factionArr = {}

class Faction:
    def __init__(self, name, abbr, rp):
        self.name = name
        self.abbr = abbr
        self.rp = rp


def load_factions():
    #read from factionList.txt
    #iterate thru each line
    #formated as "name,abbreviation,RP"
    #seperate those out, create faction object
    # add to factionARR
    print("Loading factions...")
    with open('factionsList.txt','r') as file:
        linenum = 0
        for line in file:
            # Strip newline characters and split by comma
            parts = line.strip().split(',')

            # Check if the line has exactly 3 parts
            if len(parts) == 3:
                section1, section2, section3 = parts
                print(f"Name: {section1}, Abbreviation: {section2}, RP: {section3}")
                newFac = Faction(section1, section2, section3)
                factionArr[line].append(newFac)
            else:
                print(f"Invalid Record in Faction List: {line.strip()}")

            linenum += 1

def save_factions():
    print("Saving factions...")
    with open('factionsList.txt','w') as file:
        for faction in factionArr:
            part1 = faction.name
            part2 = faction.abbr
            part3 = faction.rp
            file.write(f"{part1},{part2},{part3}\n")
    print("Done")
