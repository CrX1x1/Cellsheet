import STORAGE as storage
import ti_system

for name in ("TEST0", "TESTASDFGH", "0TEST"): #testing boundaries of ti_system
    try:
        ti_system.store_list(name, [1,2,3])
    except:
        print("failed", name)
# okay, so 5 character limit... another reason to flip off Texas Instruments
sheet_name = "T" # okay, list names have to be all caps, edited to be just a single letter lol
sample = [["1234", ""]+[""]*98, ["ABCDEF", "6"]+[""]*98]

storage.save(sample, sheet_name)

#reload
loaded = storage.load(sheet_name)

#assert loaded == sample, "nope"
#failed, time to see what is different
for c in range(len(sample)):
    for r in range(len(sample[0])):
        if sample[c][r] != loaded[c][r]:
            print("diff", c, r,)
            print(repr(sample[c][r]), repr(loaded[c][r]))

# test missing sheet

missing = storage.load("nope")
print("missing returned", repr(missing))