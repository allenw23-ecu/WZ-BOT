assetArr = []

class asset:
    def __init__(self, name, av):
        self.name = name
        self.av = av

def load_assets():
    print("Loading Assets...")
    with open('assetList.txt','r') as file:
        linenum = 0
        for line in file:
            # Strip newline characters and split by comma
            parts = line.strip().split(',')

            # Check if the line has exactly 2 parts
            if len(parts) == 2:
                section1, section2 = parts
                print(f"Name: {section1}, Abbreviation: {section2}")
                newAsset = asset(section1, section2)
                assetArr[linenum].append(newAsset)
            else:
                print(f"Invalid Record in Asset List: {line.strip()}")
            linenum += 1

def save_assets():
    print("Saving Assets...")
    with open('assetList.txt','w') as file:
        for asset in assetArr:
            part1 = asset.name
            part2 = asset.av
            file.write(f"{part1},{part2}\n")
    print("Done")