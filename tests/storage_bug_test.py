from ti_system import recall_list
from STORAGE import *
sheet = 'S'
meta = recall_list(meta_name(sheet))
print(meta)

num_cols = int(meta[1])
chunk_counts = meta[2:2+num_cols]

for c in range(num_cols):
    mask = read_list(mask_name(sheet, c))
    data = read_list(data_name(sheet, c))
    print(mask[:6] if isinstance(mask, list) else mask)
    print(data[:6] if isinstance(data, list) else data)
    for j in range(chunk_counts[c]):
        ch = read_list(chunk_name(sheet, c, j))
        print("chunk %s, %s" % (c, j), [(type(x).__name__, x) for x in ch[:6]] if isinstance(ch, list) else ch)