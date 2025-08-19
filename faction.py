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