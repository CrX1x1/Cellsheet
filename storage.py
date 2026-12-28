# stores the tables to an OS list
# thru the use of ti_system.store_list
import ti_system
# first of all, it's contrained asf, integers only.
#i'll have to put utf-8 in each element of the lists
#which means i can only fit 4 chracters bruh
#assuming the max number is 2^32 being the most reliable
#which i tested to be perfectly true
# what if the text is number only? I should have a way to distinguish so it can save a bit of space.

#define int_limit (1 << 32)-1
# oh, right, this isn't C
int_limit = (1 << 32)-1

def int_or_str(value):
    try:
        float(value)
        return True
    except ValueError:
        return False
    except:
        raise TypeError("Have you considered not putting weird types in a int/str checker?")

# maybe I can use a `type` list that is 1 if string and 0 if int.
# it can be directly parallel to the column of the table itself...

#first, a saver and loader
# wait, what if i have a global saved sheets list... interesting...

# Note: an OS list can only store 100 elements... That's a feature, not a bug, not my fking problem!

# ok, time to shush and do just one column for now

#helpers
def load_registery():
    # load saved tables from OS list
    pass

# coercion here
def _normalize_columns(table):
    # turn whatever main.py returns to a clean list of columns
    return [list(col) for col in table]
def _cols_to_table(cols):
    # turn list of columns back to table that main.py expects
    return list(zip(*cols)) # i'll trust autocomplete on this
def _to_number(cell):
    # turns numeric looking values to real numbers
    try:
        return float(cell)
    except:
        return cell

# resizing and masking
def _build_type_mask(column):
    return [0 if int_or_str(x) else 1 for x in column]
def bit_length(num):
    if num == 0:
        return 1
    length = 0
    while num:
        length += 1
        num >>= 1
    return length
def max_len(column):
    # get bit length of fattest thing in list.
    highest = 0
    for item in column:
        # assuming that str of numbers are regular ass numbers
        item = _to_number(item)
        # noted that if any None objects slip in, it might cause some problems
        # but I don't care lol
        if isinstance(item, str):
            if not item:
                continue
            length = bit_length(int.from_bytes(item.encode("utf-8"), "little"))
            if length > highest:
                highest = length
    return highest
    # I am assuming that numbers are always 32 bit, which is probably fair.
    # zero just means it's all numbers. REMEMBER THAT
def _chunk_count(max_len):
    #convert max_len to how many 32 bit OS lists that column needs.
    # 1 for numeric only
    # ceiling of max_len/32 pretty much
    # formula of ceiling division derived from AI overview LOL
    if max_len == 0:
        return 0 # 0 for numbers, like i said before, i blame the autocomplete for changing it up
    return (max_len + 31) // 32

# packing and unpacking
def pack_str_chunks(text, chunks):
    #utf-8 encode the textand split into numbers
    #perhaps I can also pad with zero
    data = text.encode("utf-8")
    out = []
    for chunk in range(chunks):
        piece = data[chunk*4:(chunk+1)*4]
        out.append(int.from_bytes(piece, "little") if piece else 0)
    return out

def unpack_str_chunks(chunks):
    # take cell slices and turn it back to bytes
    data = bytearray()
    for chunk in chunks:
        data.extend(chunk.to_bytes(4, "little"))
    return bytes(data).rstrip(b"\x00").decode("utf-8") # very long one-liner indeed, strip padding and decode

# naming
def isalnum(name):
    # cramped asf calculator micropython strikes again
    return name.isalpha() or name.isdigit()
def sanitize(name, max_len=8): # if programs can only be 8 characters, then maybe lists are the same
    cleaned = "".join(c for c in str(name) if isalnum(c))
    return cleaned[:max_len]

# don't tell me that % formatting isn't peak
def meta_name(name):
    return "%sMT" % sanitize(name)
def mask_name(name, c_idx):
    return "%sM%d" % (sanitize(name), c_idx)
def data_name(name, c_idx):
    return "%sD%d" % (sanitize(name), c_idx)
def chunk_name(name, col_idx, chunk_idx):
    return "%sC%d%d" % (sanitize(name), col_idx, chunk_idx)


# smol wrappers for TI functions but with validation
def write_list(name, data):
    # validate and then save
    #wait, ti_system already checks for these lol
    '''
    for item in data:
        if item is None:
            raise ValueError("data cannot contain None")
        if not (isinstance(item, int) or isinstance(item, float)):
            raise ValueError("data must be list of numbers")
    '''
    # what should I check for? maybe empty lists get skipped
    # and make sure it's a list and not a generator or something
    
    # no empty names, just in case
    if not name or not isinstance(name, str):
        raise ValueError("name must be a non-empty string")

    if isinstance(data, str) or isinstance(data, bytes):
        raise ValueError("who do you think you are, did you flip name and data?")
    
    if not isinstance(data, list):
        #try conversion
        try:
            data = list(data)
        except:
            raise ValueError("data must be a list")
    # kill any overflowed values, 32 bit
    cleaned = []
    for d in data:
        if isinstance(d, int):
            cleaned.append(d & int_limit)
        else:
            cleaned.append(d)
    # save to TI system here
    ti_system.store_list(str(name), cleaned)
def read_list(name):
    try:
        data = ti_system.recall_list(str(name))
    except:
        return False
    # what if the OS returns None? better not take chances lol, though i'm doubtful
    if data is None:
        return False
    # coerce to int if possible, else leave as float, just in case ti_system pulls a sneaky one
    for i, x in enumerate(data):
        if int(x) == x:
            data[i] = int(x)
        else:
            pass # whatever
        # it's numbers only already anyways, so no need for string check
    return data



def save(table, name): # save every edited column.
    cols = _normalize_columns(table)
    num_cols = len(cols)
    num_rows = len(cols[0]) if cols else 0

    meta = [num_cols, num_rows]

    for idx, col in enumerate(cols):
        mask = _build_type_mask(col)
        chunks = _chunk_count(max_len(col))

        vals = []
        chunk_lists = [[0] * num_rows for _ in range(chunks)]

        for i, c in enumerate(col): #index, cell
            if mask[i] == 0:
                vals.append(_to_number(c))
            else:
                vals.append(0)
                packed = pack_str_chunks(c, chunks)
                for j in range(chunks):
                    chunk_lists[j][i] = packed[j]
        # add write_list, mask_name, data_name functions later on
        # placeholder for now
        write_list(mask_name(name, idx), mask)
        write_list(data_name(name, idx), vals)
        for j in range(chunks):
            write_list(chunk_name(name, idx, j), chunk_lists[j])
        meta.append(chunks)
    # write meta last so partial writes don't look complete
    write_list(meta_name(name), meta)
    return True
def load(name): #quite literally the opposite of save; do in reverse order
    meta = read_list(meta_name(name))
    '''
    print(meta)
    input()
    for c_idx in range(meta[1]):
        m = read_list(mask_name(name, c_idx))
        d = read_list(data_name(name, c_idx))
        print(type(m), type(d))
        input()
    '''
    if not meta or len(meta) < 2:
        return False
    num_rows = meta[1]
    num_cols = meta[0]
    chunk_counts = [int(x) for x in meta[2:2+num_cols]]

    # pad missing chunk counts just in case
    while len(chunk_counts) < num_cols:
        chunk_counts.append(0)

    cols = []
    for c_idx in range(num_cols):
        mask = read_list(mask_name(name, c_idx))
        data = read_list(data_name(name, c_idx))
        if mask is False or data is False:
            return False
        num_chunks = chunk_counts[c_idx]
        chunk_lists = []
        for j in range(num_chunks):
            chunk = read_list(chunk_name(name, c_idx, j))
            if chunk is False:
                return False
            chunk_lists.append(chunk)
        col = []
        for r in range(num_rows):
            is_str = (r < len(mask) and mask[r] == 1)
            if is_str:
                cell_chunks = [round(chunk_lists[j][r]) for j in range(num_chunks)] # turns out my 32 bit assumption might be bullshit, needed this
                col.append(unpack_str_chunks(cell_chunks))
            else:
                col.append(data[r] if r < len(data) else 0) #their numbers getting floating point errors is their fault lol
        cols.append(col)
    # turn to table
    return cols # column-major

def loaded(): # list of all saved tables
    pass