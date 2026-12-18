import math

CX = CY = 240
BLACK="#000000"; WHITE="#F2EEE3"; RED="#D7261E"; YEL="#F2B90F"; BLUE="#1F4FA3"; GREY="#8C8A84"; DARK="#1B1B1B"
FONT="Jost, Futura, 'Century Gothic', Poppins, 'Avenir Next', sans-serif"

# ---- sample data (Wed 16 Dec 2026, Riga) ----
H, M, S = 10, 8, 41
DOY, WEEK, DOW, DAY, MON = 350, 51, 2, 16, "DEC"      # DOW: Mon=0
YEAR_IN_LEAP_CYCLE = 2
SUNRISE, SUNSET = 8+58/60, 15+43/60
EOT_MIN = 3
GMT_H, GMT_M = 8, 8
MOON_ILLUM_RIGHT = True   # waxing, northern hemisphere
GMST = 13.78

def pol(cx, cy, r, a):          # a: degrees clockwise from top
    t = math.radians(a)
    return cx + r*math.sin(t), cy - r*math.cos(t)

def arc(cx, cy, r, a0, a1):
    x0,y0 = pol(cx,cy,r,a0); x1,y1 = pol(cx,cy,r,a1)
    large = 1 if (a1-a0) % 360 > 180 else 0
    return f"M{x0:.2f},{y0:.2f} A{r},{r} 0 {large} 1 {x1:.2f},{y1:.2f}"

def line(cx,cy,r0,r1,a,**kw):
    x0,y0=pol(cx,cy,r0,a); x1,y1=pol(cx,cy,r1,a)
    attrs=" ".join(f'{k.replace("_","-")}="{v}"' for k,v in kw.items())
    return f'<line x1="{x0:.2f}" y1="{y0:.2f}" x2="{x1:.2f}" y2="{y1:.2f}" {attrs}/>'

def text(x,y,s,size,fill,weight=700,anchor="middle",extra=""):
    return f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" {extra}>{s}</text>'

o=[]
o.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 480" width="480" height="480" font-family="{FONT}">')
o.append('<title>Bauhaus perpetual dial — Wear OS, 480x480 (Galaxy Watch Ultra)</title>')
o.append(f'<rect id="bg" width="480" height="480" fill="{BLACK}"/>')
o.append('<circle id="guide-display" cx="240" cy="240" r="239" fill="none" stroke="#222" stroke-width="1"/>')

# ---------- 1. year ring: ecliptic longitude, 0 deg = spring equinox at top ----------
o.append('<g id="year-ring">')
seasons=[(0,90,YEL),(90,180,RED),(180,270,WHITE),(270,360,BLUE)]
for a0,a1,c in seasons:
    o.append(f'<path d="{arc(CX,CY,223,a0,a1)}" fill="none" stroke="{c}" stroke-width="18"/>')
for i in range(12):                                   # zodiac sector boundaries
    o.append(line(CX,CY,214,232,i*30,stroke=BLACK,stroke_width=3))
for d0 in (1,32,60,91,121,152,182,213,244,274,305,335):   # month starts
    a=((d0-79)/365.25*360)%360
    o.append(line(CX,CY,205,212,a,stroke=WHITE,stroke_width=2))
a_today=((DOY-79)/365.25*360)%360
o.append(line(CX,CY,196,212,a_today,stroke=WHITE,stroke_width=6).replace('<line','<line id="today-marker"'))
o.append('</g>')

# ---------- satellites ----------
R=150; r=44
def sat_pos(a): return pol(CX,CY,R,a)

# 0 deg: DATE (red)
x,y=sat_pos(0)
o.append(f'<g id="date"><circle cx="{x}" cy="{y}" r="{r}" fill="{RED}"/>')
for d in range(31):
    a=d*360/31
    past = d+1<=DAY
    w = 4 if d+1==DAY else 2.4
    col = WHITE if d+1<=DAY else WHITE
    op = 1 if past else 0.35
    o.append(line(x,y,36,42,a,stroke=col,stroke_width=w,stroke_opacity=op))
o.append(text(x,y+8,f"{DAY}",36,WHITE))
o.append(text(x,y+29,MON,17,WHITE,600)); o.append('</g>')

# 60 deg: WEEK + leap cycle (off-white)
x,y=sat_pos(60)
o.append(f'<g id="week"><circle cx="{x}" cy="{y}" r="{r}" fill="{WHITE}"/>')
for w in range(52):
    a=w*360/52
    if w+1==WEEK: o.append(line(x,y,34,43,a,stroke=RED,stroke_width=4))
    else: o.append(line(x,y,37,42,a,stroke=BLACK,stroke_width=2,stroke_opacity=1 if w+1<WEEK else 0.25))
o.append(text(x,y+8,f"{WEEK}",34,BLACK))
for i in range(4):
    sx=x-18+i*12; sy=y+17
    if i+1<=YEAR_IN_LEAP_CYCLE:
        fill = RED if i+1==YEAR_IN_LEAP_CYCLE else BLACK
        o.append(f'<rect x="{sx-3.5}" y="{sy}" width="7" height="7" fill="{fill}"/>')
    else:
        o.append(f'<rect x="{sx-3}" y="{sy+0.5}" width="6" height="6" fill="none" stroke="{BLACK}" stroke-width="1.4"/>')
o.append('</g>')

# 24h day/night discs
def a24(h): return (h-12)/24*360
cur=H+M/60+S/3600
for ident,ang,bg,fg,kind in (("sunrise",240,YEL,BLACK,"day"),("sunset",120,BLUE,WHITE,"night")):
    x,y=sat_pos(ang)
    o.append(f'<g id="{ident}"><circle cx="{x}" cy="{y}" r="{r}" fill="{bg}"/>')
    o.append(f'<circle cx="{x}" cy="{y}" r="39" fill="none" stroke="{fg}" stroke-opacity="0.28" stroke-width="3"/>')
    if kind=="day":
        a0,a1=a24(SUNRISE),a24(SUNSET); tmain=SUNRISE; length=SUNSET-SUNRISE
    else:
        a0,a1=a24(SUNSET),a24(SUNRISE)+360; tmain=SUNSET; length=24-(SUNSET-SUNRISE)
    o.append(f'<path d="{arc(x,y,39,a0,a1)}" fill="none" stroke="{fg}" stroke-width="5"/>')
    cx_,cy_=pol(x,y,39,a24(cur))
    o.append(f'<circle cx="{cx_:.1f}" cy="{cy_:.1f}" r="4.5" fill="{RED if kind=="day" else YEL}"/>')
    hh=int(tmain); mm=int(round((tmain-hh)*60))
    lh=int(length); lm=int(round((length-lh)*60))
    # triangle: up = sunrise, down = sunset
    ty0 = y-21
    if kind=="day": tri=f"{x},{ty0-7} {x-7},{ty0+4} {x+7},{ty0+4}"
    else:           tri=f"{x},{ty0+4} {x-7},{ty0-7} {x+7},{ty0-7}"
    o.append(f'<polygon points="{tri}" fill="{fg}"/>')
    o.append(text(x,y+8,f"{hh:02d}:{mm:02d}",21,fg))
    o.append(text(x,y+27,f"{lh}:{lm:02d}",16,fg,600,extra='fill-opacity="0.8"'))
    o.append('</g>')

# 180 deg: MOON + sidereal ring (black, outlined)
x,y=sat_pos(180)
o.append(f'<g id="moon-sky"><circle cx="{x}" cy="{y}" r="{r}" fill="{BLACK}" stroke="{WHITE}" stroke-width="2"/>')
for h in range(24):
    a=h*15
    o.append(line(x,y,36,41,a,stroke=WHITE,stroke_width=3 if h%6==0 else 1.6,stroke_opacity=1 if h%6==0 else 0.55))
gx,gy=pol(x,y,41,GMST/24*360)
o.append(f'<circle id="gmst-marker" cx="{gx:.1f}" cy="{gy:.1f}" r="3.6" fill="{YEL}"/>')
mr=20
o.append(f'<circle cx="{x}" cy="{y}" r="{mr}" fill="#2A2A2A"/>')
sgn = 1
o.append(f'<path d="M{x},{y-mr} A{mr},{mr} 0 0 1 {x},{y+mr} Z" fill="{WHITE}"/>')   # right half lit (first quarter)
o.append('</g>')

# 300 deg: WEEKDAY (off-white, 7 segments)
x,y=sat_pos(300)
o.append(f'<g id="weekday"><circle cx="{x}" cy="{y}" r="{r}" fill="{WHITE}"/>')
for i in range(7):
    a0=i*360/7+2.5; a1=(i+1)*360/7-2.5
    o.append(f'<path d="{arc(x,y,39,a0,a1)}" fill="none" stroke="{RED if i==DOW else BLACK}" stroke-width="{6 if i==DOW else 4}" {"" if i==DOW else "stroke-opacity=\"0.3\""}/>')
o.append(text(x,y+8,"WED",24,BLACK)); o.append('</g>')

# ---------- main dial ----------
o.append('<g id="main-dial">')
o.append(f'<circle cx="{CX}" cy="{CY}" r="78" fill="{BLACK}" stroke="{WHITE}" stroke-width="3"/>')
for i in range(12):
    a=i*30
    if i in (5,6,7): continue   # окно GMT заменяет метки 5-6-7
    if i%3==0: o.append(line(CX,CY,57,72,a,stroke=WHITE,stroke_width=6))
    else:      o.append(line(CX,CY,64,72,a,stroke=WHITE,stroke_width=3.5))
# GMT window
o.append('<g id="gmt">')
o.append(text(CX,282,"GMT",14,GREY,600,extra='letter-spacing="1.5"'))
o.append(text(CX,303,f"{GMT_H:02d}:{GMT_M:02d}",21,WHITE))
o.append('</g>')
def hand(angle,w,l0,l1,fill,idn):
    return f'<rect id="{idn}" x="{CX-w/2}" y="{CY-l1}" width="{w}" height="{l1+l0}" fill="{fill}" transform="rotate({angle:.2f} {CX} {CY})"/>'
ha=((H%12)+M/60+S/3600)*30; ma=(M+S/60)*6; sa=S*6
o.append(hand(ha,11,14,46,WHITE,"hand-hour"))
o.append(hand(ma,8,14,72,WHITE,"hand-minute"))
o.append(hand(sa,3,20,74,RED,"hand-second"))
o.append(f'<circle cx="{CX}" cy="{CY}" r="8" fill="{RED}"/><circle cx="{CX}" cy="{CY}" r="2.6" fill="{BLACK}"/>')
o.append('</g>')

# ---------- equation of time: +/-15 min, bottom, + to the right ----------
o.append('<g id="eot">')
o.append(f'<path d="{arc(CX,CY,92,150,210)}" fill="none" stroke="{WHITE}" stroke-opacity="0.35" stroke-width="1.5"/>')
for m in range(-15,16,5):
    a=180-2*m
    L=(86,98) if m==0 else (89,95)
    o.append(line(CX,CY,L[0],L[1],a,stroke=WHITE,stroke_width=2.4 if m==0 else 1.6))
ea=180-2*EOT_MIN
o.append(line(CX,CY,99,107,ea,stroke=RED,stroke_width=4).replace('<line','<line id="eot-marker"'))
o.append('</g>')

o.append('</svg>')
open('/mnt/user-data/outputs/bauhaus_perpetual_watchface.svg','w').write("\n".join(o))
import cairosvg
cairosvg.svg2png(url='/mnt/user-data/outputs/bauhaus_perpetual_watchface.svg',write_to='/home/claude/preview.png',output_width=960,output_height=960)
