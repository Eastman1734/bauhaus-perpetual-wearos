import math, cairosvg
CX=CY=240
BLACK="#000000"; WHITE="#F2EEE3"; RED="#D7261E"; YEL="#F2B90F"; BLUE="#1F4FA3"; GREY="#8C8A84"; AODC="#E6E2D6"
FONT="Jost, Futura, 'Century Gothic', sans-serif"
H,M,S=4,45,20; DOY=351; DAY=17; MON="дек"; WDAY="ЧТ"; WEEK=51; DOW=3; CYC=2
SR,SS=9+30/60,16+17/60; EOT=3; GMT="23:45"; GMST=5.5
def pol(cx,cy,r,a): t=math.radians(a); return cx+r*math.sin(t), cy-r*math.cos(t)
def arc(cx,cy,r,a0,a1):
    x0,y0=pol(cx,cy,r,a0); x1,y1=pol(cx,cy,r,a1); lg=1 if (a1-a0)%360>180 else 0
    return f"M{x0:.2f},{y0:.2f} A{r},{r} 0 {lg} 1 {x1:.2f},{y1:.2f}"
def ln(cx,cy,r0,r1,a,col,w,op=1):
    x0,y0=pol(cx,cy,r0,a); x1,y1=pol(cx,cy,r1,a)
    return f'<line x1="{x0:.2f}" y1="{y0:.2f}" x2="{x1:.2f}" y2="{y1:.2f}" stroke="{col}" stroke-width="{w}" stroke-opacity="{op}"/>'
def tx(x,y,s,sz,col,wt=700,extra=""): return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{sz}" font-weight="{wt}" fill="{col}" text-anchor="middle" {extra}>{s}</text>'
def dashed(cx,cy,r,n,a1,col,w,op=1,on=.68):
    c=2*math.pi*r/n; return f'<path d="{arc(cx,cy,r,0,a1)}" fill="none" stroke="{col}" stroke-width="{w}" stroke-opacity="{op}" stroke-dasharray="{c*on:.2f} {c*(1-on):.2f}"/>'
def hand(ang,w,l0,l1,fill=None,stroke=None,sw=3):
    f=f'fill="{fill}"' if fill else 'fill="none"'; s=f'stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<rect x="{CX-w/2}" y="{CY-l1}" width="{w}" height="{l1+l0}" {f} {s} transform="rotate({ang:.2f} {CX} {CY})"/>'
def wrap(body): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 480" width="480" height="480" font-family="{FONT}"><rect width="480" height="480" fill="#000"/><circle cx="240" cy="240" r="239" fill="none" stroke="#222"/>{body}</svg>'
sat=lambda a: pol(240,240,150,a)
ha=((H%12)+M/60+S/3600)*30; ma=(M+S/60)*6; sa=S*6

def full():
    o=[]
    for a0,a1,c in ((0,90,YEL),(90,180,RED),(180,270,WHITE),(270,360,BLUE)): o.append(f'<path d="{arc(240,240,223,a0,a1)}" fill="none" stroke="{c}" stroke-width="18"/>')
    for i in range(12): o.append(ln(240,240,214,232,i*30,BLACK,3))
    for d0 in (1,32,60,91,121,152,182,213,244,274,305,335): o.append(ln(240,240,205,212,((d0-79)/365.25*360)%360,WHITE,2))
    for k in range(4): o.append(ln(240,240,203,236,k*90,RED if k%2 else WHITE,3.5))
    at=((DOY-79)/365.25*360)%360
    tip=pol(240,240,213,at); w1=pol(240,240,199,at-4.2); w2=pol(240,240,199,at+4.2)
    o.append(ln(240,240,213,199,at,WHITE,4.5)); o.append(f'<polyline points="{w1[0]:.1f},{w1[1]:.1f} {tip[0]:.1f},{tip[1]:.1f} {w2[0]:.1f},{w2[1]:.1f}" fill="none" stroke="{WHITE}" stroke-width="4.5"/>')
    x,y=sat(0); o.append(f'<circle cx="{x}" cy="{y}" r="44" fill="{RED}"/>'+dashed(x,y,40,31,DAY*360/31,WHITE,5)+tx(x,y-34+34-0,"",1,WHITE)+tx(x,y-1,str(DAY),34,WHITE)+tx(x,y+27,MON,19,WHITE,600))
    x,y=sat(60); o.append(f'<circle cx="{x}" cy="{y}" r="44" fill="{WHITE}"/>'+dashed(x,y,40,52,WEEK*360/52,BLACK,5,1,.66)+tx(x,y+0,str(WEEK),32,BLACK))
    for k in range(1,5):
        sx=x-18+(k-1)*12-3.5; sy=y+17
        fill=(RED if k==CYC else BLACK) if k<=CYC else "none"; o.append(f'<rect x="{sx}" y="{sy}" width="7" height="7" fill="{fill}" stroke="{BLACK}" stroke-width="1.4"/>')
    x,y=sat(300); o.append(f'<circle cx="{x}" cy="{y}" r="44" fill="{WHITE}"/>')
    for i in range(7):
        a0=i*360/7+2.5; a1=(i+1)*360/7-2.5; on=i==DOW
        o.append(f'<path d="{arc(x,y,40,a0,a1)}" fill="none" stroke="{RED if on else BLACK}" stroke-width="{6 if on else 4}" stroke-opacity="{1 if on else .3}"/>')
    o.append(tx(x,y+13,WDAY,38,BLACK))
    def a24(h): return (h-12)/24*360
    cur=H+M/60+S/3600
    for ang,bg,fg,kind in ((240,YEL,BLACK,"day"),(120,BLUE,WHITE,"night")):
        x,y=sat(ang); o.append(f'<circle cx="{x}" cy="{y}" r="44" fill="{bg}"/><circle cx="{x}" cy="{y}" r="39" fill="none" stroke="{fg}" stroke-opacity=".28" stroke-width="3"/>')
        if kind=="day": a0,a1=a24(SR),a24(SS); t=SR; dl=SS-SR
        else: a0,a1=a24(SS),a24(SR)+360; t=SS; dl=24-(SS-SR)
        o.append(f'<path d="{arc(x,y,39,a0,a1)}" fill="none" stroke="{fg}" stroke-width="5"/>')
        dx,dy=pol(x,y,39,a24(cur)); o.append(f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="4.5" fill="{RED if kind=="day" else YEL}"/>')
        ty=y-21; tri=(f"{x},{ty-7} {x-7},{ty+4} {x+7},{ty+4}" if kind=="day" else f"{x},{ty+4} {x-7},{ty-7} {x+7},{ty-7}")
        op=1 if kind=="day" else .43
        o.append(f'<polygon points="{tri}" fill="{fg}" fill-opacity="{op}"/>')
        o.append(tx(x,y+8,f"{int(t):02d}:{int(round((t-int(t))*60)):02d}",22,fg)); o.append(tx(x,y+29,f"{int(dl)}:{int(round((dl-int(dl))*60)):02d}",17,fg,600,'fill-opacity="0.85"'))
    x,y=sat(180); o.append(f'<circle cx="{x}" cy="{y}" r="44" fill="#000" stroke="{WHITE}" stroke-width="2"/>')
    for h in range(24): o.append(ln(x,y,36,41,h*15,WHITE,3 if h%6==0 else 1.6,1 if h%6==0 else .55))
    gx,gy=pol(x,y,41,GMST/24*360); o.append(f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="3.6" fill="{YEL}"/><circle cx="{x}" cy="{y}" r="20" fill="#2A2A2A"/><path d="M{x},{y-20} A20,20 0 0 1 {x},{y+20} Z" fill="{WHITE}"/>')
    o.append(f'<circle cx="240" cy="240" r="78" fill="#000" stroke="{WHITE}" stroke-width="3"/>')
    for i in range(12):
        if i in (5,6,7): continue
        o.append(ln(240,240,57,72,i*30,WHITE,6) if i%3==0 else ln(240,240,64,72,i*30,WHITE,3.5))
    o.append(tx(240,287,"GMT",14,GREY,500,'letter-spacing="1.5"')+tx(240,303,GMT,21,WHITE))
    o.append(f'<path d="{arc(240,240,92,150,210)}" fill="none" stroke="{WHITE}" stroke-opacity=".35" stroke-width="1.5"/>')
    for m in range(-15,16,5): o.append(ln(240,240,86 if m==0 else 89,98 if m==0 else 95,180-2*m,WHITE,2.4 if m==0 else 1.6))
    o.append(ln(240,240,99,107,180-2*EOT,RED,4))
    o+= [hand(ha,11,14,46,WHITE),hand(ma,8,14,72,WHITE),hand(sa,3,20,74,RED),f'<circle cx="240" cy="240" r="8" fill="{RED}"/><circle cx="240" cy="240" r="2.6" fill="#000"/>']
    return wrap("".join(o))

def bigdial(outline):
    o=[]; col=AODC if outline else WHITE
    o.append(f'<circle cx="240" cy="240" r="222" fill="{"none" if outline else "#000"}" stroke="{col}" stroke-width="{3.5 if outline else 8}"/>')
    for i in range(12):
        card=i%3==0; r0,r1,wd=(184,214,14) if card else (198,214,9)
        o.append(f'<rect x="{240-wd/2}" y="{240-r1}" width="{wd}" height="{r1-r0}" fill="{"none" if outline else col}" {f"stroke={chr(34)}{col}{chr(34)} stroke-width={chr(34)}2.2{chr(34)}" if outline else ""} transform="rotate({i*30} 240 240)"/>')
    o.append(tx(240,104,str(DAY),42,col))
    if outline:
        o+= [hand(ha,31,-40+40+0,130,stroke=col)[0:0], ]
    return o

def focus():
    o=bigdial(False)
    o.append(tx(240,318,"GMT",20,GREY,500)+tx(240,360,GMT,40,WHITE))
    o+=[hand(ha,31,40,130,fill=WHITE),hand(ma,22,40,205,fill=WHITE),hand(sa,8,56,210,fill=RED),f'<circle cx="240" cy="240" r="22" fill="{RED}"/><circle cx="240" cy="240" r="7" fill="#000"/>']
    return wrap("".join(o))

def aod():
    o=bigdial(True)
    o=[p for p in o if p]
    o+=[hand(ha,31,40,130,stroke=AODC),hand(ma,22,40,205,stroke=AODC),f'<circle cx="240" cy="240" r="8" fill="{AODC}"/><circle cx="240" cy="240" r="2.6" fill="#000"/>']
    return wrap("".join(o))


THEMES=[("primary","#f2b90f","#d7261e","#1f4fa3","#f2eee3"),("weimar","#d8a31a","#b03a2e","#2f5d8a","#e6dcc3"),("itten","#ffc20e","#f0551b","#1d6fa8","#f4efe6"),
        ("albers","#e8a33d","#c2571a","#6b7f3a","#ede3cf"),("kandinsky","#f7d154","#e2403a","#3b3fb6","#f0ebf4"),("moholy","#bdbab2","#d7261e","#3a3f47","#f2eee3")]
import sys
def setpal(t):
    global YEL,RED,BLUE,WHITE,AODC
    YEL,RED,BLUE,WHITE=t[1].upper(),t[2].upper(),t[3].upper(),t[4].upper(); AODC=WHITE
if __name__=="__main__":
    from PIL import Image
    setpal(THEMES[0])
    for nm,f in (("full",full),("focus",focus),("aod",aod)):
        open(f"/mnt/user-data/outputs/preview_{nm}.svg","w").write(f())
        cairosvg.svg2png(bytestring=f().encode(),write_to=f"/home/claude/prev_{nm}.png",output_width=720,output_height=720)
    tiles=[]
    for t in THEMES:
        setpal(t); cairosvg.svg2png(bytestring=full().encode(),write_to="/tmp/t.png",output_width=420,output_height=420); tiles.append(Image.open("/tmp/t.png").convert("RGB"))
    W3=3*420+4*16; c=Image.new("RGB",(W3,2*420+3*16),(24,24,24))
    for k,im in enumerate(tiles): c.paste(im,(16+(k%3)*436,16+(k//3)*436))
    c.save("/home/claude/prev_themes.png")
    ims=[Image.open(f"/home/claude/prev_{n}.png").convert("RGB") for n in ("full","focus","aod")]
    W=sum(i.width for i in ims)+40; m=Image.new("RGB",(W,720),(24,24,24)); x=0
    for i in ims: m.paste(i,(x,0)); x+=i.width+20
    m.save("/home/claude/prev_all.png"); print("ok")
