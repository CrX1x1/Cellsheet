# rewrite of ti_graphics that is actually truely fast...
# everything appends to a buffer and then paint() should
# dump everything to sys.stdout for maximum efficiency lols

# here lies the formatting that was disclosed by a
# respected calculator dev

'''
`g.setColor((r,g,b))`  =>  `ESC[r;g;b;0G`
`g.setPen(style,size)`  =>  `ESC[style;size;1G`
`g.setPixel(x,y,(r,g,b))`  =>  `ESC[x;y;r;g;b;2G`
`g.drawArc(x,y,w,h,start,sweep)`  =>  `ESC[x;y;w;h;start;sweep;3G`
`g.drawLine(x1,y1,x2,y2)`  =>  `ESC[x1;y1;x2;y2;4G`
`g.drawPolyLine([(x1,y1),...])`  =>  `ESC[x1;y1;...;xn;yn;5G`
`g.drawRect(x,y,w,h)`  =>  `ESC[x;y;w;h;6G`
`g.fillArc(x,y,w,h,start,sweep)`  =>  `ESC[x;y;w;h;start;sweep;7G`
`g.fillCircle(cx,cy,r)`  =>  `ESC[left;top;d;d;0;3600;7G` with left = cx − r, top = cy − r, d = 2r
`g.fillPolygon([(x1,y1),...])`  =>  `ESC[x1;y1;...;xn;yn;8G`
`g.fillRect(x,y,w,h)`  =>  `ESC[x;y;w;h;9G`
`g.drawString(text,x,y)`  =>  `ESC[x;y;10G` then the text then `ETX`
`g.drawImage(name,x,y)`  =>  `ESC[12G` then the AppVar name then `ETX` then `ESC[x;y;13G`
`g.pushImage(x,y,w,h)`  =>  `ESC[x;y;w;h;14G`
`g.popImage()`  =>  `ESC[15G`
`g.cls()`  =>  `ESC[19G`
`g.setFont(font)`  =>  `ESC[font;20G`
'''

import sys

buf = []

ESC = "\x1b["
ETX = "\x03"

# I think I can skip the try except to sac safety for speed instead

def setColor(color: tuple):
    global buf
    buf.append(ESC + "%d;%d;%d;0G" % color)
def setPen(style,size):
    global buf
    buf.append(ESC + "%d;%d;1G" % (style,size))
def setPixel(x,y,color):
    global buf
    buf.append(ESC + "%d;%d;%d;%d;%d;2G" % (x,y,color[0],color[1],color[2]))
    # unpacking doesn't work right, so i'll just do it manually
def drawArc(x,y,w,h,start,sweep):
    global buf
    buf.append(ESC + "%d;%d;%d;%d;%d;%d;3G" % (x,y,w,h,start,sweep))
def drawLine(x1,y1,x2,y2):
    global buf
    buf.append(ESC + "%d;%d;%d;%d;4G" % (x1,y1,x2,y2))
def drawPolyLine(points):
    global buf
    temp = []
    for p in points:
        temp.append("%d;%d" % p)
    buf.append(ESC + ";".join(temp) + ";5G")

def drawRect(x,y,w,h):
    global buf
    buf.append(ESC + "%d;%d;%d;%d;6G" % (x,y,w,h))
def fillArc(x,y,w,h,start,sweep):
    global buf
    buf.append(ESC + "%d;%d;%d;%d;%d;%d;7G" % (x,y,w,h,start,sweep))
def fillCircle(cx,cy,r):
    global buf
    buf.append(ESC + "%d;%d;%d;%d;0;3600;7G" % (cx-r,cy-r,2*r,2*r))
def fillPolygon(points):
    # a comment was here but I misunderstood it
    '''for p in points[1:]:
        buf.append("%d;%d;" % p)'''
    global buf
    temp = []
    for p in points:
        temp.append("%d;%d" % p)
    buf.append(ESC + ";".join(temp) + ";8G")
def fillRect(x,y,w,h):
    global buf
    buf.append(ESC + "%d;%d;%d;%d;9G" % (x,y,w,h))
def drawString(text,x,y):
    global buf
    buf.append(ESC + "%d;%d;10G" % (x,y))
    buf.append(text)
    buf.append(ETX)
def drawImage(name,x,y):
    global buf
    buf.append(ESC + "12G")
    buf.append(name)
    buf.append(ETX)
    buf.append(ESC + "%d;%d;13G" % (x,y))
def pushImage(x,y,w,h):
    global buf
    buf.append(ESC + "%d;%d;%d;%d;14G" % (x,y,w,h))
def popImage():
    global buf
    buf.append(ESC + "15G")
def cls():
    global buf
    buf.append(ESC + "19G")
def setFont(font):
    global buf
    buf.append(ESC + "%d;20G" % font)
def paint():
    global buf
    sys.stdout.write("".join(buf)) # maybe there needs to be a newline at the end, but i'll test first.
    # no newline needed, works just fine without it
    buf = []