try:
    #import storage
    import storage
    import gfx as ti_graphics
    import formula
except ImportError:
    # eat sh*t, Texas Instruments
    import STORAGE as storage
    import GFX as ti_graphics
    import FORMULA as formula
#import ti_graphics # rest in peace, ti_graphics, you were too slow for me
import ti_sys # alias for ti_system, works too
# ti_graphics functions referenced by this file, just planning
ti_graphics_functions = ["setColor", "fillRect", "drawRect", "drawString"]
sheet_name = "S" # such restrictive list name rules from texas instruments, grrr(5 characters and alnum only)
fill = "" #start as blank obviously
# main graphical application for users
table = storage.load(sheet_name)
if not table:
    table = [[fill]*100]#just turn everything to fill and 1 column if first time or ram reset.

#defines
# shown elements per column
# so given that each letter is 16 tall, and the screen is 210 pixels
# lets just say 11 visible rows per column
rows = 10
cols = 6
cell_w = 46
cell_h = 16 #seems like a balanced size
gutter_w = 44 # space to put row number
header_h = 16 # more space to put column letters
# globals
## selected cell (col, row)
s_c = 0 # effectively column A
s_r = 0 # effectively row 1
## old selected cell, so we can draw over it
o_s_c = 0
o_s_r = 0
## current cell at top left corner/origin of viewport
o_c = 0
o_r = 0
# old viewport
o_view = []

def col_to_letter(c):
    # a-z then aa, ab, etc
    if c < 26:
        return chr(ord('A') + c)
    return chr(ord('A') + c//26 - 1) + chr(ord('A') + c%26) # uhh, i'll just trust whatever this autocomplete gave me
    # confirmed, just limit to 500 columns and this works fine(or even just 100, it's a calculator after all)
def letter_to_col(l):
    label = l.strip().upper()
    idx = 0
    for ch in label:
        if not ('A' <= ch <= 'Z'):
            raise ValueError("seriously not done with putting garbage in here?")
        idx = idx*26 + ord(ch) - ord('A')+1
    return idx-1
def get_view():
    #given origin and rows/columns, return view
    # fill with fill if missing
    view = []
    for c in range(o_c, o_c+cols):
        row = []
        for r in range(o_r, o_r+rows):
            # actually, now i can hook into formula evaluation here if needed
            data = table[c][r] if c < len(table) and r < len(table[c]) else fill
            # so if it's a formula, get its value
            if isinstance(data, str) and data.startswith("="):
                evaled = engine.eval_cell(c, r, table)
                row.append(evaled if evaled is not None else data) # i'll come back to you
            else:
                row.append(data)
        view.append(row)
    return view # i'll trust the autocomplete for now
def diff(view1, view2):
    # aaaa, fill missing spots with variable fill
    '''n1, n2 = len(view1), len(view2)
    n = max(n1, n2)
    # returning indices that differ to use less graphical writes.
    out = []
    for i in range(n):
        a = view1[i] if i < n1 else fill
        b = view2[i] if i < n2 else fill
        if a != b:
            out.append(i)
    return out
    # reminder to self, origin is top left of viewport'''
    # refactoring this, per cell instead
    # may or may not have used some AI for this
    dirty = []
    cols = max(len(view1), len(view2))
    for c in range(cols):
        col1 = view1[c] if c < len(view1) else []
        col2 = view2[c] if c < len(view2) else []
        rows = max(len(col1), len(col2))
        for r in range(rows):
            a = col1[r] if r < len(col1) else fill
            b = col2[r] if r < len(col2) else fill
            if a != b:
                dirty.append((c, r))
    return dirty
def set_cell(c, r, val):
    # procedurally generate new columns if needed
    while len(table) <= c:
        table.append([fill]*len(table[0]))
    table[c][r] = val

def scroll(dc, dr):
    global s_c, s_r, o_c, o_r
    # save old selected cell
    #o_s_c, o_s_r = s_c, s_r
    s_c += dc #change selected cell
    s_r += dr
    # constrain
    s_c = max(0, s_c)
    s_r = max(0, s_r)
    # and the maximum index of table
    pre_constrain = (s_c, s_r)
    s_c = min(s_c, 100) # cap columns at 100, budget cuts, amiright
    s_r = min(s_r, len(table[0])-1)
    constrained = (s_c, s_r)
    #debug(repr(pre_constrain)+repr(constrained))
    # change viewport to adjust by doing this:
    scrolled_x = False
    scrolled_y = False
    if s_c >= o_c + cols:
        o_c = s_c - cols + 1
        scrolled_x = True
    if s_r >= o_r + rows:
        o_r = s_r - rows + 1
        scrolled_y = True
    if s_c < o_c:
        o_c = s_c
        scrolled_x = True
    if s_r < o_r:
        o_r = s_r
        scrolled_y = True
    if scrolled_x:
        draw_header()
    if scrolled_y:
        draw_gutter()
    draw_coords()
def cell_pos(c, r):
    # viewport position to screen
    # oh come on, the status bar eats 30 pixels
    x = gutter_w + (c-o_c)*cell_w
    y = header_h + (r-o_r)*cell_h + 30
    return x, y
def update_cell(c, r):
    # only draw if inside viewport
    if not (o_c <= c < o_c+cols and o_r <= r < o_r+rows):
        return
    # update here
    ## get value first
    val = table[c][r] if c < len(table) and r < len(table[c]) else fill
    x, y = cell_pos(c, r)
    # draw cel first
    ti_graphics.setColor((255,255,255))
    ti_graphics.fillRect(x, y, cell_w, cell_h)
    # selected cell should be red i guess
    if c == s_c and r == s_r:
        ti_graphics.setColor((255,0,0))
    else:
        ti_graphics.setColor((0,0,0))
    ti_graphics.drawRect(x, y, cell_w, cell_h)
    ti_graphics.setColor((0,0,0))
    # text draws from bottom left/that is where the origin is
    ti_graphics.drawString(str(val)[:4], x+2, y+2)

def update(force = False):
    global o_view, o_s_c, o_s_r
    # get diffed cells
    # get cells that must be refreshed
    current = get_view()
    # for everything in dirty, convert back to cell and update it
    if force:
        # just redraw the whole damn viewport
        for r in range(o_r, o_r+rows):
            for c in range(o_c, o_c+cols):
                update_cell(c, r)
    else:
        # may or may not be AI assisted, though i could've done it myself
        for c_off, r_off in diff(o_view, current):
            update_cell(o_c+c_off, o_r+r_off)
    # diff() ignores selection, so redraw that too
    # but don't redraw if scrolling past viewport because it stays on the same spot
    if (o_s_c != s_c or o_s_r != s_r):
        if o_s_c >= 0 and o_s_r >= 0:
            update_cell(o_s_c, o_s_r)
        update_cell(s_c, s_r)

    #wait a minute, i have to save viewport since last update
    o_view = current
    # don't forget selection
    o_s_c, o_s_r = s_c, s_r
    ti_graphics.paint() # new function, flushes buffer
    # i'll test on calculator before deciding whether or not to put it in update_cell or not


#test 1
'''
table[0][0] = 123456
update_cell(0,0)
input() # so the calculator doesn't close it
''' #passed

# time to start the state machine
# gui working first, then formulas

# the gutter and header space, finally not useless
# couldn't get them to align right, so i used ai lol
# looked better, but still needed to be polished by me
# and then ai polished my polish of its code, wow
def draw_gutter():
    ti_graphics.setColor((150, 150, 150))
    ti_graphics.fillRect(0, 46, gutter_w, rows * cell_h)
    for i in range(rows):
        r = o_r + i
        y = i * cell_h + 46
        ti_graphics.setColor((0, 0, 0))
        ti_graphics.drawRect(0, y, gutter_w, cell_h)
        ti_graphics.drawString(str(r + 1), 2, y + 2)
    ti_graphics.paint()

def draw_header():
    ti_graphics.setColor((150, 150, 150))
    ti_graphics.fillRect(0, 30, gutter_w, header_h)
    ti_graphics.fillRect(gutter_w, 30, cols * cell_w, header_h)
    ti_graphics.setColor((0, 0, 0))
    ti_graphics.drawRect(0, 30, gutter_w, header_h)
    for i in range(cols):
        c = o_c + i
        x = i * cell_w + gutter_w
        ti_graphics.drawRect(x, 30, cell_w, header_h)
        ti_graphics.drawString(col_to_letter(c), x + 2, 32)
    ti_graphics.paint()
# asked ai about this, thought it was too simple to need ai, and did it myself lmao
def draw_coords():
    label = col_to_letter(s_c) + str(s_r+1)
    ti_graphics.setColor((150, 150, 150))
    ti_graphics.fillRect(0, 30, gutter_w, header_h)
    ti_graphics.setColor((0,0,0))
    ti_graphics.drawString(label, 2, 32)
    ti_graphics.paint()



# text box to see live buffer
def draw_buf(writing=False):
    global buf
    '''
    global buf
    temp = buf # right, python syntax is annoying like that
    ti_graphics.setColor((255,255,255))
    ti_graphics.fillRect(0,220, 300, 20)
    ti_graphics.setColor((0,0,0))
    # if writing, show cursor
    if writing:
        temp = buf + '|'
    ti_graphics.drawString(temp, 0, 220)'''
    # this references the last comment in this function
    # no longer than 16 chars
    if len(buf) > 16:
        buf = buf[:16]
    # time to beautify this
    # draw a little box to encase the text
    # draw over with white
    ti_graphics.setColor((255,255,255))
    ti_graphics.fillRect(1,221, 298, 18)
    # border plus text
    ti_graphics.setColor((0,0,0))
    ti_graphics.drawRect(0,221, 300, 18)
    ti_graphics.drawString(buf+'|' if writing else buf, 2, 223)
    # now that I think about it, why not just put the text length validation here lmao, who cares if it's not drawing, it's called in the right place
    ti_graphics.paint()


# draw the input mode
def draw_mode():
    # bye bye, you are gonna have to move to the bottom right corner because you got evicted by the column labels
    global mode
    ti_graphics.setColor((0,0,0))
    #rectangle under the letter
    ti_graphics.fillRect(308, 224, 12, 16)
    ti_graphics.setColor((255,255,255))
    if mode == input_type.alpha:
        ti_graphics.drawString('A', 309, 226)
    if mode == input_type.num:
        ti_graphics.drawString('1', 309, 226)
    if mode == input_type.second:
        ti_graphics.drawString('↑', 309, 226) # ehh, i think the os can render that glyph with extended chars
    ti_graphics.paint()

#debugging function
def debug(msg):
    # draw white bar on top of screen and put message
    ti_graphics.setColor((255,255,255))
    ti_graphics.fillRect(0,30,320,16) # all the way at the bottom
    ti_graphics.setColor((0,0,0))
    ti_graphics.drawString(msg, 0, 30)
    # should it need paint? probably not, i won't bother
class states:
    nav = 0
    edit = 1
alpha = {
    41: 'a',
    42: 'b',
    43: 'c',
    51: 'd',
    52: 'e',
    53: 'f',
    54: 'g',
    55: 'h',
    61: 'i',
    62: 'j',
    63: 'k',
    64: 'l',
    65: 'm',
    71: 'n',
    72: 'o',
    73: 'p',
    74: 'q',
    75: 'r',
    81: 's',
    82: 't',
    83: 'u',
    84: 'v',
    85: 'w',
    91: 'x',
    92: 'y',
    93: 'z',
    # more symbols
    102: ' ', #space, if you couldn't see it
    103: ':',
    104: '?'

}
num = {
    72: '7',
    73: '8',
    74: '9',
    82: '4',
    83: '5',
    84: '6',
    92: '1',
    93: '2',
    94: '3',
    102: '0',
    # symbols
    55: '/',
    65: '*',
    75: '-',
    85: '+',
    51: '^',
    62: ',',
    63: '(',
    64: ')',
}

second = {
    # 41 is special, i'll have it open up the >, <, = palette
    # never mind, just equal sign for now
    41: '=',
    63: '{',
    64: '}',
    65: 'e',
    72: 'u',
    73: 'v',
    74: 'w',
    75: '[',
    85: ']',
    103: 'i',
}
class input_type:
    alpha = 0 # no uppercase, not needed... and to copy the nspire's app
    num = 1
    second = 2
state = states.nav
buf = table[s_c][s_r] # ehh, element A1 is always inited lol
mode = input_type.num
engine = formula.Engine()
update(force=True) # initial draw
draw_mode()
draw_header()
draw_gutter()
draw_buf()
while True:
    key = ti_sys.getKey(0) # huh, i swear that ti_sys.get_key worked before... it was ti_system that had the alias, fk, whatever
    # latch to alpha or second because high priority
    if key == 31:
        if mode != input_type.alpha:
            mode = input_type.alpha
            draw_mode()
        else:
            mode = input_type.num
            draw_mode()
    if key == 21:
        if mode != input_type.second:
            mode = input_type.second
            draw_mode()
        else:
            mode = input_type.num
            draw_mode()
    if state == states.nav:
        # detect arrow keys
        moved = False
        if key == 24: #left
            scroll(-1, 0)
            moved = True
        elif key == 25: #up
            scroll(0, -1)
            moved = True
        elif key == 26: #right
            scroll(1, 0)
            moved = True
        elif key == 34: #down
            # damn autocomplete making up keys, key 27 doesn't exist
            scroll(0, 1)
            moved = True
        # enter key enters edit mode
        elif key == 105:
            state = states.edit
            '''
            # set buffer to current cell value if possible
            try:
                buf = str(table[s_c][s_r]) # it exists
            except:
                buf = '' # doesn't exist, create new'''
            # fk, cursor hasn't updated from here
            draw_buf(writing = True)
        elif key == 45: #clear, save and exit
            #~~ or maybe i change it to the mode key, clear can set the cell to blank~~ applied
            set_cell(s_c, s_r, '')
            update()
        elif key == 22: #mode
            storage.save(table, sheet_name)
            break
        if moved:
            # users would probably want a full version of the thing in the cell lol
            try:
                buf = str(table[s_c][s_r])
            except:
                buf = ''
            draw_buf() # after this addition, the one for the enter key is useless
            update()
    elif state == states.edit:
        # i'll put keys before the if key== spot now
        if mode == input_type.alpha:
            if key in alpha:
                buf += alpha[key]
                draw_buf(writing = True)
        if mode == input_type.second:
            if key in second:
                buf += second[key]
                draw_buf(writing = True)
        if mode == input_type.num:
            if key in num:
                buf += num[key]
                draw_buf(writing = True)
        # delete is backspace
        if key == 23:
            buf = buf[:-1]
            draw_buf(writing = True)
        # clear is just wipe the cell
        if key == 45:
            buf = ''
            draw_buf(writing = True)
        # enter key = commit
        if key == 105:
            set_cell(s_c, s_r, buf) # dumb autocomplete, use the damn function smh
            state = states.nav
            draw_buf() # get rid of cursor
            update()
# Wait, this is huge, someone in the calculator community
# finally leaked the secret sauce for fast graphics
# i'll integrate it when I'm done with the formula part