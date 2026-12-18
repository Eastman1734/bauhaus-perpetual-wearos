"""Option icons with large readable text (the watch-face editor shows the icon as the main picture)."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/home/claude/wf")
from gen3 import CITIES, TZ2, TZ_PLACE
FONT = "/home/claude/fonts/Jost-Bold.ttf"; FONTM = "/home/claude/fonts/Jost-Medium.ttf"
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/wf/out3/drawable-nodpi/"
os.makedirs(OUT, exist_ok=True); S = 192; W = (255,255,255,255)

def fit(draw, text, path, maxw, start):
    for sz in range(start, 10, -2):
        f = ImageFont.truetype(path, sz)
        if draw.textlength(text, font=f) <= maxw: return f
    return ImageFont.truetype(path, 12)

def card(lines):
    im = Image.new("RGBA", (S, S), (0,0,0,0)); d = ImageDraw.Draw(im)
    fonts = [fit(d, t, p, 182, sz) for t,p,sz in lines]
    hs = [f.size for f in fonts]; total = sum(hs) + 6*(len(lines)-1); y = (S-total)//2 - 4
    for (t,_,_), f in zip(lines, fonts):
        w = d.textlength(t, font=f); d.text(((S-w)/2, y), t, font=f, fill=W); y += f.size + 6
    return im

HYPH = {'Екатеринбург':['Екатерин-','бург'],'Новосибирск':['Новоси-','бирск'],'Красноярск':['Красно-','ярск'],'Челябинск':['Челя-','бинск'],'Петербург':['Петер-','бург']}
def split(name):
    if name in HYPH: return HYPH[name]                      # break long names at a space or hyphen into two lines
    if len(name) <= 9: return [name]
    for sep in (" ", "-"):
        if sep in name:
            a, b = name.split(sep, 1); return [a + ("-" if sep == "-" else ""), b]
    return [name]

for i, en, ru, lat in CITIES:
    lines = [(t, FONT, 50) for t in split(ru)] + [(f"{lat:.1f}°", FONTM, 38)]
    card(lines).save(OUT + f"ic_city_{i}.png")
for i, label, off in TZ2:
    card([(label, FONT, 52), (TZ_PLACE[i][0], FONTM, 34)]).save(OUT + f"ic_tz_{i}.png")
print(len(os.listdir(OUT)), "icons in", OUT)
