import math, os
from xml.sax.saxutils import escape

CX = CY = 240
W = lambda s: escape(s, {'"': "&quot;"})

BLACK="#ff000000"; WHITE="#fff2eee3"; RED="#ffd7261e"; YEL="#fff2b90f"; BLUE="#ff1f4fa3"; GREY="#ff8c8a84"; MOONDK="#ff2a2a2a"
def a(color, alpha):  # color with alpha 0..255
    return "#%02x%s" % (alpha, color[3:])

def pol(cx, cy, r, ang):
    t = math.radians(ang); return cx + r*math.sin(t), cy - r*math.cos(t)

# ---------- primitive builders ----------
def ellipse(cx, cy, r, fill=None, stroke=None, thk=0, tr=""):
    s = f'<Ellipse x="{cx-r:.2f}" y="{cy-r:.2f}" width="{2*r:.2f}" height="{2*r:.2f}">'
    if stroke: s += f'<Stroke color="{stroke}" thickness="{thk}"/>'
    if fill:   s += f'<Fill color="{fill}"/>'
    return s + tr + '</Ellipse>'

def rect(x, y, w, h, fill=None, stroke=None, thk=0, tr=""):
    s = f'<Rectangle x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}">'
    if stroke: s += f'<Stroke color="{stroke}" thickness="{thk}"/>'
    if fill:   s += f'<Fill color="{fill}"/>'
    return s + tr + '</Rectangle>'

def line(cx, cy, r0, r1, ang, color, thk):
    x0,y0 = pol(cx,cy,r0,ang); x1,y1 = pol(cx,cy,r1,ang)
    return f'<Line startX="{x0:.2f}" startY="{y0:.2f}" endX="{x1:.2f}" endY="{y1:.2f}"><Stroke color="{color}" thickness="{thk}" cap="BUTT"/></Line>'

def arc(cx, cy, r, a0, a1, color, thk, dash=None, tr=""):
    d = f' dashIntervals="{dash}"' if dash else ""
    return (f'<Arc centerX="{cx}" centerY="{cy}" width="{2*r}" height="{2*r}" startAngle="{a0}" endAngle="{a1}" direction="CLOCKWISE">'
            f'<Stroke color="{color}" thickness="{thk}" cap="BUTT"{d}/>{tr}</Arc>')

def T(target, expr): return f'<Transform target="{target}" value="{W(expr)}"/>'

def draw(inner, x=0, y=0, w=480, h=480, extra="", tr="", name=None):
    n = f' name="{name}"' if name else ""
    x,y,w,h = (int(round(v)) for v in (x,y,w,h))
    return f'<PartDraw x="{x}" y="{y}" width="{w}" height="{h}"{n} {extra}>{inner}{tr}</PartDraw>'

def text(x, y, w, h, tmpl, params, size, color, font="jost_bold", align="CENTER", name=None):
    n = f' name="{name}"' if name else ""
    x,y,w,h = (int(round(v)) for v in (x,y,w,h))
    ps = "".join(f'<Parameter expression="{W(p)}"/>' for p in params)
    return (f'<PartText x="{x}" y="{y}" width="{w}" height="{h}"{n}><Text align="{align}">'
            f'<Font family="{font}" size="{size}" color="{color}"><Template>{W(tmpl)}{ps}</Template></Font></Text></PartText>')

def static_text(x, y, w, h, s, size, color, font="jost_medium", align="CENTER"):
    x,y,w,h = (int(round(v)) for v in (x,y,w,h))
    return (f'<PartText x="{x}" y="{y}" width="{w}" height="{h}"><Text align="{align}">'
            f'<Font family="{font}" size="{size}" color="{color}">{W(s)}</Font></Text></PartText>')

def helper(name, expr, default=0):
    """hidden carrier: computes a value and publishes it as [REFERENCE.name]"""
    return (f'<Group name="h_{name}" x="0" y="0" width="1" height="1" alpha="0">'
            f'{T("scaleX", expr)}<Reference name="{name}" source="scaleX" defaultValue="{default}"/></Group>')

def R(name): return f"[REFERENCE.{name}]"

# ---------- WFF expression building blocks ----------
def dg(c):
    s = "-1000"
    for i in range(9, -1, -1):
        s = f'({c}=="{i}"?{i}:{s})'
    return s

BRAD = "rad(360*([DAY_OF_YEAR]-81)/365)"
EOT = f"(9.87*sin(2*{BRAD})-7.53*cos({BRAD})-1.5*sin({BRAD}))"

def p_year(y):  # ISO-year helper p(y)
    return f"(({y})+floor(({y})/4)-floor(({y})/100)+floor(({y})/400))%7"
def has53(y):
    return f"({p_year(y)}==4?1:({p_year(y+'-1')}==3?1:0))"
ISO_WD = "(([DAY_OF_WEEK]+5)%7+1)"
ISO_W0 = f"floor(([DAY_OF_YEAR]-{ISO_WD}+10)/7)"
ISO_WEEK = f"({ISO_W0}<1?(52+{has53('[YEAR]-1')}):({ISO_W0}==53?({has53('[YEAR]')}==1?53:1):{ISO_W0}))"
LEAP_POS = "([YEAR]%4==0?4:[YEAR]%4)"

CITIES = [("riga","Riga",56.95),("moscow","Moscow",55.75),("spb","Saint Petersburg",59.93),
          ("ekb","Yekaterinburg",56.84),("tyumen","Tyumen",57.15),("kaliningrad","Kaliningrad",54.71),
          ("tallinn","Tallinn",59.44),("vilnius","Vilnius",54.69),("minsk","Minsk",53.90),
          ("kyiv","Kyiv",50.45),("warsaw","Warsaw",52.23),("berlin","Berlin",52.52),
          ("london","London",51.51),("newyork","New York",40.71),("istanbul","Istanbul",41.01),("dubai","Dubai",25.20)]

# ---------- sun module (one per complication slot) ----------
def sun_complication(p, kind, cx, cy):
    """p: reference prefix, kind: 'day' (sunrise disc) or 'night' (sunset disc). local coords 88x88"""
    TXT = "[COMPLICATION.TEXT]"
    L = f"textLength({TXT})"
    fg = BLACK if kind == "day" else WHITE
    dot = RED if kind == "day" else YEL
    h = []
    h.append(helper(p+"HS", f'(subText({TXT},1,2)==":"?1:2)', 2))
    h.append(helper(p+"HR", f'({R(p+"HS")}==1?{dg(f"subText({TXT},0,1)")}:(10*{dg(f"subText({TXT},0,1)")}+{dg(f"subText({TXT},1,2)")}))', -1000))
    h.append(helper(p+"MN", f'(10*{dg(f"subText({TXT},{R(p+'HS')}+1,{R(p+'HS')}+2)")}+{dg(f"subText({TXT},{R(p+'HS')}+2,{R(p+'HS')}+3)")})', -1000))
    ispm = f'(subText({TXT},{L}-2,{L}-1)=="P"?1:0)'
    isam = f'(subText({TXT},{L}-2,{L}-1)=="A"?1:0)'
    h.append(helper(p+"E", f'({ispm}+{isam}>0?((({R(p+"HR")}%12)+12*{ispm})*60+{R(p+"MN")}):({R(p+"HR")}*60+{R(p+"MN")}))', -1))
    now = "([HOUR_0_23]*60+[MINUTE])"
    h.append(helper(p+"N", f'[DAY_OF_YEAR]+({R(p+"E")}>=0?({R(p+"E")}<={now}?1:0):0)', 1))
    n = R(p+"N")
    h.append(helper(p+"D", f'0-asin(0.39779*cos(rad(0.98565*({n}+10)+1.914*sin(rad(0.98565*({n}-2))))))', 0))
    lat, d = R("LAT"), R(p+"D")
    h.append(helper(p+"HA", f'deg(acos(clamp((cos(rad(90.833))-sin(rad({lat}))*sin({d}))/(cos(rad({lat}))*cos({d})),-1,1)))', 60))
    e, ha = R(p+"E"), R(p+"HA")
    fallback = f'(720+[TIMEZONE_OFFSET_MINUTES_DST]-[TIMEZONE_OFFSET_MINUTES]-{EOT})'
    h.append(helper(p+"NOON", f'({e}>=0?({e}<720?{e}+4*{ha}:{e}-4*{ha}):{fallback})', 720))
    noon = R(p+"NOON")
    h.append(helper(p+"SR", f'{noon}-4*{ha}', 540))
    h.append(helper(p+"SS", f'{noon}+4*{ha}', 940))
    h.append(helper(p+"DL", f'8*{ha}', 400))
    main = R(p+"SR") if kind == "day" else R(p+"SS")
    h.append(helper(p+"T", f'round({main})', 540))
    t = R(p+"T")
    out = "".join(h)
    # arc: day arc from sunrise, night arc from sunset (24h dial: noon at top)
    start = f'((({R(p+"SR")}-720)/4)%360+360)%360' if kind == "day" else f'((({R(p+"SS")}-720)/4)%360+360)%360'
    sweep = f'{R(p+"DL")}/4' if kind == "day" else f'360-{R(p+"DL")}/4'
    arc_tr = T("startAngle", start) + T("endAngle", f'{start}+{sweep}')
    out += draw(arc(44, 44, 39, 0, 1, fg, 5, tr=arc_tr), 0, 0, 88, 88)
    # current time dot
    out += draw(ellipse(44, 0.5+4.5, 4.5, fill=dot), 0, 0, 88, 88, 'pivotX="0.5" pivotY="0.5"', T("angle", f'({now}-720)/4'))
    # icon: opaque = system value, dimmed = calculated
    sysmatch = f'({e}>=0?({e}<720?1:0):0)' if kind == "day" else f'({e}>=0?({e}>=720?1:0):0)'
    img = "tri_up" if kind == "day" else "tri_down"
    out += (f'<PartImage x="37" y="14" width="14" height="11" tintColor="{fg}"><Image resource="{img}"/>'
            f'{T("alpha", f"{sysmatch}==1?255:110")}</PartImage>')
    out += text(0, 30, 88, 28, "%02d:%02d", [f'round(({t}-{t}%60)/60)', f'round({t}%60)'], 21, fg)
    dl = R(p+"DL")
    out += text(0, 56, 88, 20, "%d:%02d", [f'round((round({dl})-round({dl})%60)/60)', f'round(round({dl})%60)'], 16, a(fg, 200), "jost_medium")
    return out

# ---------- build scene ----------
def build():
    S = []   # scene elements (interactive layer)
    # city -> latitude reference
    opts = "".join(f'<ListOption id="{i}"><Group name="lat_{i}" x="0" y="0" width="1" height="1" alpha="0" scaleX="{lat}">'
                   f'<Reference name="LAT_{i}" source="scaleX" defaultValue="0"/></Group></ListOption>' for i,_,lat in CITIES)
    S.append(f'<ListConfiguration id="city">{opts}</ListConfiguration>')
    S.append(helper("LAT", "+".join(R("LAT_"+i) for i,_,_ in CITIES), 56.95))

    act = []   # active (non-ambient) group content
    # --- year ring ---
    ring = ""
    for a0, a1, c in ((0,90,YEL),(90,180,RED),(180,270,WHITE),(270,360,BLUE)):
        ring += arc(240, 240, 223, a0, a1, c, 18)
    for i in range(12): ring += line(240,240,214,232,i*30,BLACK,3)
    for d0 in (1,32,60,91,121,152,182,213,244,274,305,335):
        ring += line(240,240,205,212,((d0-79)/365.25*360)%360,WHITE,2)
    act.append(draw(ring, name="year_ring"))
    act.append(draw(rect(237,196,6,16,fill=WHITE), extra='pivotX="0.5" pivotY="0.5"',
                    tr=T("angle", "([DAY_OF_YEAR]-79)/365.25*360"), name="today_marker"))

    def disc(cx, cy, fill, stroke=None):
        return draw(ellipse(cx,cy,44,fill=fill,stroke=stroke,thk=2 if stroke else 0))
    sat = lambda ang: pol(240,240,150,ang)

    # --- date (red) ---
    x,y = sat(0)
    act.append(disc(x,y,RED))
    dash31 = f"{2*math.pi*39/31*0.68:.2f} {2*math.pi*39/31*0.32:.2f}"
    act.append(draw(arc(x,y,39,0,360,a(WHITE,90),6,dash31) +
                    arc(x,y,39,0,1,WHITE,6,dash31,T("endAngle","[DAY]*360/31"))))
    act.append(text(x-44,y-22,88,44,"%d",["[DAY]"],36,WHITE))
    act.append(text(x-44,y+17,88,24,"%s",["[MONTH_S]"],17,WHITE,"jost_medium"))

    # --- week + leap-year cycle (off-white) ---
    x,y = sat(60)
    act.append(disc(x,y,WHITE))
    dash52 = f"{2*math.pi*39.5/52*0.66:.2f} {2*math.pi*39.5/52*0.34:.2f}"
    act.append(draw(arc(x,y,39.5,0,360,a(BLACK,64),6,dash52) +
                    arc(x,y,39.5,0,1,BLACK,6,dash52,T("endAngle",f"{ISO_WEEK}*360/52"))))
    act.append(text(x-44,y-22,88,44,"%d",[ISO_WEEK],34,BLACK))
    for k in range(1,5):
        sx = x-18+(k-1)*12-3.5; sy = y+17
        act.append(draw(rect(sx,sy,7,7,stroke=BLACK,thk=1.4)))
        act.append(draw(rect(sx,sy,7,7,fill=BLACK), tr=T("alpha", f"{LEAP_POS}>{k}?255:0")))
        act.append(draw(rect(sx,sy,7,7,fill=RED),   tr=T("alpha", f"{LEAP_POS}=={k}?255:0")))

    # --- weekday (off-white, 7 segments, Monday at top) ---
    x,y = sat(300)
    act.append(disc(x,y,WHITE))
    for i in range(7):
        a0=i*360/7+2.5; a1=(i+1)*360/7-2.5
        act.append(draw(arc(x,y,39,a0,a1,a(BLACK,77),4)))
        dow = (i+1)%7+1   # Mon -> 2 ... Sat -> 7, Sun -> 1
        act.append(draw(arc(x,y,39,a0,a1,RED,6), tr=T("alpha", f"[DAY_OF_WEEK]=={dow}?255:0")))
    act.append(text(x-44,y-14,88,28,"%s",["[DAY_OF_WEEK_S]"],24,BLACK))

    # --- moon + sidereal ring (black disc, outlined) ---
    x,y = sat(180)
    act.append(draw(ellipse(x,y,44,fill=BLACK,stroke=WHITE,thk=2)))
    ticks = "".join(line(x,y,36,41,h*15,WHITE if h%6==0 else a(WHITE,140),3 if h%6==0 else 1.6) for h in range(24))
    act.append(draw(ticks))
    GMST0 = 6.7  # replaced below by computed constant
    gmst = f"(({GMST_CONST})+0.0657098*([DAY_OF_YEAR]-1)+1.002738*((([HOUR_0_23]*60+[MINUTE]-[TIMEZONE_OFFSET_MINUTES_DST])%1440+1440)%1440)/60)%24"
    act.append(draw(ellipse(44,44-41,3.6,fill=YEL), x-44, y-44, 88, 88, 'pivotX="0.5" pivotY="0.5"', T("angle", f"({gmst})/24*360")))
    pr = "360*[MOON_PHASE_POSITION]/29.53"
    act.append(draw(ellipse(x,y,20,fill=MOONDK)))
    act.append(draw(arc(x,y,10,0,180,WHITE,20,tr=T("startAngle","[MOON_PHASE_POSITION]<15?0:180")+T("endAngle","[MOON_PHASE_POSITION]<15?180:360"))))
    wexp = f"40*abs(cos(rad({pr})))"
    for col, cond in ((WHITE, "([MOON_PHASE_POSITION]>7&amp;&amp;[MOON_PHASE_POSITION]<22)"),):
        pass
    # crescent phases: terminator ellipse is dark; gibbous: white. phase day 0..28: gibbous for 7.4..22.1 (excluding)
    wh = '([MOON_PHASE_POSITION]>7?([MOON_PHASE_POSITION]<22?255:0):0)'
    dk = '([MOON_PHASE_POSITION]>7?([MOON_PHASE_POSITION]<22?0:255):255)'
    for col, al in ((WHITE, wh), (MOONDK, dk)):
        act.append(draw(f'<Ellipse x="220" y="{y-20:.2f}" width="40" height="40"><Fill color="{col}"/>'
                        f'{T("width", wexp)}{T("x", f"{x}-{wexp}/2")}</Ellipse>', tr=T("alpha", al)))

    # --- main dial ---
    dial = ellipse(240,240,78,fill=BLACK,stroke=WHITE,thk=3)
    for i in range(12):
        if i in (5,6,7): continue
        dial += line(240,240,57,72,i*30,WHITE,6) if i%3==0 else line(240,240,64,72,i*30,WHITE,3.5)
    act.append(draw(dial, name="main_dial"))
    act.append(static_text(190,271,100,18,"GMT",14,GREY,"jost_medium"))
    utc = "((([HOUR_0_23]*60+[MINUTE]-[TIMEZONE_OFFSET_MINUTES_DST])%1440+1440)%1440)"
    act.append(text(180,288,120,28,"%02d:%02d",[f"round(({utc}-{utc}%60)/60)", f"round({utc}%60)"],21,WHITE))
    # EoT scale + marker
    eot = arc(240,240,92,150,210,a(WHITE,90),1.5)
    for m in range(-15,16,5):
        eot += line(240,240,86 if m==0 else 89, 98 if m==0 else 95, 180-2*m, WHITE, 2.4 if m==0 else 1.6)
    act.append(draw(eot, name="eot_scale"))
    act.append(draw(rect(238,134,4,8,fill=RED), extra='pivotX="0.5" pivotY="0.5"',
                    tr=T("angle", f"180-2*clamp({EOT},-15,15)"), name="eot_marker"))
    # hands
    act.append(draw(rect(234.5,194,11,60,fill=WHITE), extra='pivotX="0.5" pivotY="0.5"', tr=T("angle","([HOUR_0_11]+[MINUTE]/60)*30"), name="hand_hour"))
    act.append(draw(rect(236,168,8,86,fill=WHITE), extra='pivotX="0.5" pivotY="0.5"', tr=T("angle","[MINUTE_SECOND]*6"), name="hand_minute"))
    act.append(draw(rect(238.5,166,3,94,fill=RED), extra='pivotX="0.5" pivotY="0.5"', tr=T("angle","[SECOND]*6"), name="hand_second"))
    act.append(draw(ellipse(240,240,8,fill=RED)+ellipse(240,240,2.6,fill=BLACK)))
    # static backing of the sun discs
    for ang, bg, fg in ((240,YEL,BLACK),(120,BLUE,WHITE)):
        x,y = sat(ang)
        act.append(draw(ellipse(x,y,44,fill=bg)+ellipse(x,y,39,stroke=a(fg,72),thk=3)))

    amb_var = '<Variant mode="AMBIENT" target="alpha" value="0"/>'
    S.append(f'<Group name="active" x="0" y="0" width="480" height="480">{amb_var}{"".join(act)}</Group>')

    # complications (sunrise / sunset)
    for slot, ang, kind in ((1,240,"day"),(2,120,"night")):
        x,y = sat(ang)
        content = sun_complication(f"S{slot}_", kind, x, y)
        S.append(f'<ComplicationSlot slotId="{slot}" name="sun_{kind}" x="{int(round(x-44))}" y="{int(round(y-44))}" width="88" height="88" supportedTypes="SHORT_TEXT" isCustomizable="TRUE">'
                 f'<DefaultProviderPolicy defaultSystemProvider="SUNRISE_SUNSET" defaultSystemProviderType="SHORT_TEXT"/>'
                 f'<BoundingOval x="0" y="0" width="88" height="88"/>'
                 f'<Complication type="SHORT_TEXT">{content}</Complication>{amb_var}</ComplicationSlot>')

    # ambient (AOD) layer: outline only, minimal lit pixels
    amb = draw(ellipse(240,240,78,stroke=WHITE,thk=2))
    for i in (0,3,6,9): amb += line(240,240,60,72,i*30,WHITE,4)
    amb += ""
    amb_layer = amb
    amb_layer += draw(rect(235,196,10,58,stroke=WHITE,thk=2), extra='pivotX="0.5" pivotY="0.5"', tr=T("angle","([HOUR_0_11]+[MINUTE]/60)*30"))
    amb_layer += draw(rect(236.5,170,7,84,stroke=WHITE,thk=2), extra='pivotX="0.5" pivotY="0.5"', tr=T("angle","[MINUTE]*6"))
    # (note: draw() wrappers above are nested inside one PartDraw by design below)
    return S, amb

def amb_group():
    inner = ellipse(240,240,78,stroke=WHITE,thk=2)
    for i in (0,3,6,9): inner += line(240,240,60,72,i*30,WHITE,4)
    parts = draw(inner)
    parts += draw(rect(235,196,10,58,stroke=WHITE,thk=2), extra='pivotX="0.5" pivotY="0.5"', tr=T("angle","([HOUR_0_11]+[MINUTE]/60)*30"))
    parts += draw(rect(236.5,170,7,84,stroke=WHITE,thk=2), extra='pivotX="0.5" pivotY="0.5"', tr=T("angle","[MINUTE]*6"))
    parts += text(210,330,60,28,"%d",["[DAY]"],22,WHITE)
    return (f'<Group name="ambient" x="0" y="0" width="480" height="480" alpha="0">'
            f'<Variant mode="AMBIENT" target="alpha" value="255"/>{parts}</Group>')

# GMST at Jan 1 0h UT (hours), computed for 2026; drifts +-3 min over the leap cycle
def gmst_jan1(year):
    jd = 367*year - int(7*(year+int((1+9)/12))/4) + int(275*1/9) + 1 + 1721013.5
    D = jd - 2451545.0
    return (18.697374558 + 24.06570982441908*D) % 24
GMST_CONST = round(gmst_jan1(2026), 4)

def document():
    scene, _ = build()
    head = ('<?xml version="1.0" encoding="utf-8"?>\n'
            '<WatchFace width="480" height="480" clipShape="CIRCLE">'
            '<Metadata key="CLOCK_TYPE" value="ANALOG"/><Metadata key="PREVIEW_TIME" value="10:08:32"/>'
            '<UserConfigurations><ListConfiguration id="city" displayName="City (sunrise/sunset)" defaultValue="riga">'
            + "".join(f'<ListOption id="{i}" displayName="{n}"/>' for i,n,_ in CITIES) +
            '</ListConfiguration></UserConfigurations>'
            '<Scene backgroundColor="#ff000000">')
    return head + "".join(scene) + amb_group() + '</Scene></WatchFace>'

if __name__ == "__main__":
    xml = document()
    os.makedirs("/home/claude/wf/out", exist_ok=True)
    open("/home/claude/wf/out/watchface.xml","w",encoding="utf-8").write(xml)
    print("bytes", len(xml), "GMST_CONST", GMST_CONST)
