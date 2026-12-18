import math, os, sys
sys.path.insert(0, "/home/claude/wf")
from gen_wff import (ellipse, rect, line, arc, T, W, pol, dg, helper, R, ISO_WEEK, LEAP_POS, EOT, GMST_CONST)

# ---- colour roles come from the user-selected theme (ColorConfiguration "theme") ----
YEL  = "[CONFIGURATION.theme.0]"
RED  = "[CONFIGURATION.theme.1]"
BLUE = "[CONFIGURATION.theme.2]"
WHITE= "[CONFIGURATION.theme.3]"      # "paper"
BLACK= "#ff000000"; GREY = "#ff8c8a84"; MOONDK = "#ff2a2a2a"

THEMES = [  # id, label, yellow, red, blue, paper   (Bauhaus palettes)
 ("primary","Primary",  "#f2b90f","#d7261e","#1f4fa3","#f2eee3"),
 ("weimar","Weimar",    "#d8a31a","#b03a2e","#2f5d8a","#e6dcc3"),
 ("itten","Itten",      "#ffc20e","#f0551b","#1d6fa8","#f4efe6"),
 ("albers","Albers",    "#e8a33d","#c2571a","#6b7f3a","#ede3cf"),
 ("kandinsky","Kandinsky","#f7d154","#e2403a","#3b3fb6","#f0ebf4"),
 ("moholy","Moholy",    "#bdbab2","#d7261e","#3a3f47","#f2eee3"),
]
CITIES = [("ekb","Yekaterinburg","Екатеринбург",56.84),("tyumen","Tyumen","Тюмень",57.15),("chelyabinsk","Chelyabinsk","Челябинск",55.16),
 ("perm","Perm","Пермь",58.01),("omsk","Omsk","Омск",54.99),("novosibirsk","Novosibirsk","Новосибирск",55.03),
 ("surgut","Surgut","Сургут",61.25),("khm","Khanty-Mansiysk","Ханты-Мансийск",61.00),("ufa","Ufa","Уфа",54.74),
 ("kazan","Kazan","Казань",55.79),("moscow","Moscow","Москва",55.75),("spb","Saint Petersburg","Санкт-Петербург",59.93),
 ("nn","Nizhny Novgorod","Нижний Новгород",56.33),("samara","Samara","Самара",53.20),("krasnoyarsk","Krasnoyarsk","Красноярск",56.01),
 ("riga","Riga","Рига",56.95),("tallinn","Tallinn","Таллин",59.44),("vilnius","Vilnius","Вильнюс",54.69),
 ("minsk","Minsk","Минск",53.90),("kyiv","Kyiv","Киев",50.45),("warsaw","Warsaw","Варшава",52.23),("berlin","Berlin","Берлин",52.52),
 ("london","London","Лондон",51.51),("istanbul","Istanbul","Стамбул",41.01),("dubai","Dubai","Дубай",25.20),("newyork","New York","Нью-Йорк",40.71)]
TZ2 = [("utc","GMT",0),("p1","GMT+1",60),("p3","GMT+3",180),("p4","GMT+4",240),("p8","GMT+8",480),("m5","GMT-5",-300)]
DEFAULT_LAT = 56.84
TZ_PLACE = {'utc':('Гринвич','Greenwich'),'p1':('Берлин','Berlin'),'p3':('Москва','Moscow'),'p4':('Дубай','Dubai'),'p8':('Пекин','Beijing'),'m5':('Нью-Йорк','New York')}

FOC = '[CONFIGURATION.mode]=="focus"'
ALPHA_FULL, ALPHA_FOCUS = f"{FOC}?0:255", f"{FOC}?255:0"
ii = lambda v: int(round(v))
PIV = 'pivotX="0.5" pivotY="0.5"'
AMB = '<Variant mode="AMBIENT" target="alpha" value="0"/>'

def draw(inner, x=0, y=0, w=480, h=480, extra="", tr="", name=None, alpha=None):
    n = f' name="{name}"' if name else ""; al = f' alpha="{alpha}"' if alpha is not None else ""
    return f'<PartDraw x="{ii(x)}" y="{ii(y)}" width="{ii(w)}" height="{ii(h)}"{n}{al} {extra}>{inner}{tr}</PartDraw>'

def ptext(x, y, w, h, tmpl, params, size, color, font="jost_bold", align="CENTER", auto=False, static=False, alpha=None):
    au = ' isAutoSize="TRUE"' if auto else ""; al = f' alpha="{alpha}"' if alpha is not None else ""
    body = W(tmpl) if static else (f'<Template>{W(tmpl)}' + "".join(f'<Parameter expression="{W(p)}"/>' for p in params) + '</Template>')
    return (f'<PartText x="{ii(x)}" y="{ii(y)}" width="{ii(w)}" height="{ii(h)}"{al}><Text align="{align}"{au}>'
            f'<Font family="{font}" size="{size}" color="{color}">{body}</Font></Text></PartText>')

def grp(name, inner, x=0, y=0, w=480, h=480, extra="", tr="", launch=None):
    l = f'<Launch target="{launch}"/>' if launch else ""
    return f'<Group name="{name}" x="{ii(x)}" y="{ii(y)}" width="{ii(w)}" height="{ii(h)}" {extra}>{tr}{inner}{l}</Group>'

def dash(r, n, on=0.68): c = 2*math.pi*r/n; return f"{c*on:.2f} {c*(1-on):.2f}"

# ------------- sun module (inside complication slots) -------------
def sun_complication(p, kind):
    TXT = "[COMPLICATION.TEXT]"; L = f"textLength({TXT})"
    fg = BLACK if kind == "day" else WHITE
    dotc = RED if kind == "day" else YEL
    h = []
    h.append(helper(p+"HS", f'(subText({TXT},1,2)==":"?1:2)', 2))
    h.append(helper(p+"HR", f'({R(p+"HS")}==1?{dg(f"subText({TXT},0,1)")}:(10*{dg(f"subText({TXT},0,1)")}+{dg(f"subText({TXT},1,2)")}))', -1000))
    h.append(helper(p+"MN", f'(10*{dg(f"subText({TXT},{R(p+'HS')}+1,{R(p+'HS')}+2)")}+{dg(f"subText({TXT},{R(p+'HS')}+2,{R(p+'HS')}+3)")})', -1000))
    ispm = f'(subText({TXT},{L}-2,{L}-1)=="P"?1:0)'; isam = f'(subText({TXT},{L}-2,{L}-1)=="A"?1:0)'
    h.append(helper(p+"E", f'({ispm}+{isam}>0?((({R(p+"HR")}%12)+12*{ispm})*60+{R(p+"MN")}):({R(p+"HR")}*60+{R(p+"MN")}))', -1))
    now = "([HOUR_0_23]*60+[MINUTE])"; e = R(p+"E")
    # tomorrow's date only when the shown event is a sunrise AND it is already past noon (i.e. after sunset);
    # a stale/past event earlier the same day keeps today's date
    h.append(helper(p+"N", f'[DAY_OF_YEAR]+({e}>=0?({e}<720?({now}>=720?1:0):0):0)', 1))
    h.append(helper(p+"G", f'2*3.14159265/365*({R(p+"N")}-1)', 0)); g = R(p+"G")
    h.append(helper(p+"D", f'0.006918-0.399912*cos({g})+0.070257*sin({g})-0.006758*cos(2*{g})+0.000907*sin(2*{g})-0.002697*cos(3*{g})+0.00148*sin(3*{g})', 0))
    d = R(p+"D"); lat = R("LAT")
    h.append(helper(p+"HA", f'deg(acos(clamp((cos(rad(90.833))-sin(rad({lat}))*sin({d}))/(cos(rad({lat}))*cos({d})),-1,1)))', 60)); ha = R(p+"HA")
    fb = f'(720+[TIMEZONE_OFFSET_MINUTES_DST]-[TIMEZONE_OFFSET_MINUTES]-{EOT})'
    h.append(helper(p+"NOON", f'({e}>=0?({e}<720?{e}+4*{ha}:{e}-4*{ha}):{fb})', 720)); noon = R(p+"NOON")
    h.append(helper(p+"SR", f'{noon}-4*{ha}', 540)); h.append(helper(p+"SS", f'{noon}+4*{ha}', 940)); h.append(helper(p+"DL", f'8*{ha}', 400))
    main = R(p+"SR") if kind == "day" else R(p+"SS")
    h.append(helper(p+"T", f'round({main})', 540)); t = R(p+"T")
    start = f'((({R(p+"SR" if kind=="day" else p+"SS")}-720)/4)%360+360)%360'
    sweep = f'{R(p+"DL")}/4' if kind == "day" else f'360-{R(p+"DL")}/4'
    vis = draw(arc(44,44,39,0,1,fg,5,tr=T("startAngle",start)+T("endAngle",f'{start}+{sweep}')), 0,0,88,88)
    vis += draw(ellipse(44,5,4.5,fill=dotc), 0,0,88,88, PIV, T("angle", f'({now}-720)/4'))
    sysm = f'({e}>=0?({e}<720?1:0):0)' if kind == "day" else f'({e}>=0?({e}>=720?1:0):0)'
    vis += (f'<PartImage x="37" y="13" width="14" height="11" tintColor="{fg}"><Image resource="{"tri_up" if kind=="day" else "tri_down"}"/>'
            f'{T("alpha", f"{sysm}==1?255:110")}</PartImage>')
    vis += ptext(0,29,88,30,"%02d:%02d",[f'round(({t}-{t}%60)/60)', f'round({t}%60)'],22,fg)
    dl = R(p+"DL")
    vis += ptext(0,56,88,22,"%d:%02d",[f'round((round({dl})-round({dl})%60)/60)', f'round(round({dl})%60)'],17,fg,"jost_medium",alpha=215)
    return "".join(h) + grp("vis_"+p, vis, 0,0,88,88, tr=T("alpha", ALPHA_FULL))

def big_marks(outline=False):
    s = ""
    for i in range(12):
        card = i % 3 == 0; r0, r1, wd = (184, 214, 14) if card else (198, 214, 9)
        x = 240 - wd/2
        s += draw(rect(x, 240-r1, wd, r1-r0, stroke=WHITE, thk=2.2) if outline else rect(x, 240-r1, wd, r1-r0, fill=WHITE), extra=f'{PIV} angle="{i*30}"')
    return s

def utc_min(): return "((([HOUR_0_23]*60+[MINUTE]-[TIMEZONE_OFFSET_MINUTES_DST])%1440+1440)%1440)"
def tz2_offset():
    s = "0"
    for i,_,off in reversed(TZ2): s = f'([CONFIGURATION.tz2]=="{i}"?{off}:{s})'
    return s
def lat_expr():
    s = str(DEFAULT_LAT)
    for i,_,_,lat in reversed(CITIES): s = f'([CONFIGURATION.city]=="{i}"?{lat}:{s})'
    return s

def build():
    S = [helper("LAT", lat_expr(), DEFAULT_LAT)]
    sat = lambda ang: pol(240,240,150,ang)
    def disc_group(name, ang, inner, launch=None):
        x,y = sat(ang); return grp(name, inner, x-44, y-44, 88, 88, launch=launch)
    F = []
    ring = ""
    for a0, a1, c in ((0,90,YEL),(90,180,RED),(180,270,WHITE),(270,360,BLUE)): ring += arc(240,240,223,a0,a1,c,18)
    for i in range(12): ring += line(240,240,214,232,i*30,BLACK,3)
    for d0 in (1,32,60,91,121,152,182,213,244,274,305,335): ring += line(240,240,205,212,((d0-79)/365.25*360)%360,WHITE,2)
    for k in range(4): ring += line(240,240,203,236,k*90,RED if k%2 else WHITE,3.5)
    F.append(draw(ring, name="year_ring"))
    arrow = (line(240,240,213,199,0,WHITE,4.5) +
             f'<Line startX="240" startY="27" endX="231.5" endY="40.5"><Stroke color="{WHITE}" thickness="4.5" cap="BUTT"/></Line>'
             f'<Line startX="240" startY="27" endX="248.5" endY="40.5"><Stroke color="{WHITE}" thickness="4.5" cap="BUTT"/></Line>')
    F.append(draw(arrow, extra=PIV, tr=T("angle","([DAY_OF_YEAR]-79)/365.25*360"), name="today_arrow"))
    # date
    dr = draw(ellipse(44,44,44,fill=RED),0,0,88,88)
    dr += draw(arc(44,44,40,0,360,WHITE,5,dash(40,31)),0,0,88,88,alpha=90)
    dr += draw(arc(44,44,40,0,1,WHITE,5,dash(40,31),T("endAngle","[DAY]*360/31")),0,0,88,88)
    dr += ptext(0,14,88,38,"%d",["[DAY]"],34,WHITE) + ptext(0,53,88,24,"%s",["[MONTH_S]"],19,WHITE,"jost_medium",auto=True)
    F.append(disc_group("date", 0, dr, "CALENDAR"))
    # week
    wr = draw(ellipse(44,44,44,fill=WHITE),0,0,88,88)
    wr += draw(arc(44,44,40,0,360,BLACK,5,dash(40,52,.66)),0,0,88,88,alpha=64)
    wr += draw(arc(44,44,40,0,1,BLACK,5,dash(40,52,.66),T("endAngle",f"{ISO_WEEK}*360/52")),0,0,88,88)
    wr += ptext(0,18,88,38,"%d",[ISO_WEEK],32,BLACK)
    for k in range(1,5):
        sx = 44-18+(k-1)*12-3.5; sy = 61
        wr += draw(rect(sx,sy,7,7,stroke=BLACK,thk=1.4),0,0,88,88)
        wr += draw(rect(sx,sy,7,7,fill=BLACK),0,0,88,88,tr=T("alpha",f"{LEAP_POS}>{k}?255:0"))
        wr += draw(rect(sx,sy,7,7,fill=RED),0,0,88,88,tr=T("alpha",f"{LEAP_POS}=={k}?255:0"))
    F.append(disc_group("week", 60, wr))
    # weekday  (fixed size, no auto-shrink)
    kr = draw(ellipse(44,44,44,fill=WHITE),0,0,88,88)
    base = "".join(arc(44,44,40,i*360/7+2.5,(i+1)*360/7-2.5,BLACK,4) for i in range(7))
    kr += draw(base,0,0,88,88,alpha=77)
    for i in range(7):
        kr += draw(arc(44,44,40,i*360/7+2.5,(i+1)*360/7-2.5,RED,6),0,0,88,88,tr=T("alpha",f"[DAY_OF_WEEK]=={(i+1)%7+1}?255:0"))
    kr += ptext(4,18,80,52,"%s",["[DAY_OF_WEEK_S]"],38,BLACK)
    F.append(disc_group("weekday", 300, kr, "CALENDAR"))
    # sun backings
    for ang, bg, fg in ((240,YEL,BLACK),(120,BLUE,WHITE)):
        F.append(disc_group(f"sunback{ang}", ang, draw(ellipse(44,44,44,fill=bg),0,0,88,88)+draw(ellipse(44,44,39,stroke=fg,thk=3),0,0,88,88,alpha=72)))
    # moon + sidereal ring
    mr = draw(ellipse(44,44,44,fill=BLACK,stroke=WHITE,thk=2),0,0,88,88)
    mr += draw("".join(line(44,44,36,41,hh*15,WHITE,3) for hh in range(0,24,6)),0,0,88,88)
    mr += draw("".join(line(44,44,36,41,hh*15,WHITE,1.6) for hh in range(24) if hh%6),0,0,88,88,alpha=140)
    gmst = f"(({GMST_CONST})+0.0657098*([DAY_OF_YEAR]-1)+1.002738*{utc_min()}/60)%24"
    mr += draw(ellipse(44,3,3.6,fill=YEL),0,0,88,88,PIV,T("angle",f"({gmst})/24*360"))
    mr += draw(ellipse(44,44,20,fill=MOONDK),0,0,88,88)
    mr += draw(arc(44,44,10,0,180,WHITE,20,tr=T("startAngle","[MOON_PHASE_POSITION]<15?0:180")+T("endAngle","[MOON_PHASE_POSITION]<15?180:360")),0,0,88,88)
    wexp = "40*abs(cos(rad(360*[MOON_PHASE_POSITION]/29.53)))"
    wh = '([MOON_PHASE_POSITION]>7?([MOON_PHASE_POSITION]<22?255:0):0)'; dk = '([MOON_PHASE_POSITION]>7?([MOON_PHASE_POSITION]<22?0:255):255)'
    for col, al in ((WHITE, wh), (MOONDK, dk)):
        mr += draw(f'<Ellipse x="24" y="24" width="40" height="40"><Fill color="{col}"/>{T("width",wexp)}{T("x",f"44-{wexp}/2")}</Ellipse>',0,0,88,88,tr=T("alpha",al))
    F.append(disc_group("moon", 180, mr))
    # small dial
    dial = ellipse(240,240,78,fill=BLACK,stroke=WHITE,thk=3)
    for i in range(12):
        if i in (5,6,7): continue
        dial += line(240,240,57,72,i*30,WHITE,6) if i%3==0 else line(240,240,64,72,i*30,WHITE,3.5)
    F.append(draw(dial, name="main_dial"))
    eot = arc(240,240,92,150,210,WHITE,1.5)
    F.append(draw(eot,alpha=90) + draw("".join(line(240,240,86 if m==0 else 89, 98 if m==0 else 95, 180-2*m, WHITE, 2.4 if m==0 else 1.6) for m in range(-15,16,5)), name="eot_scale"))
    F.append(draw(rect(238,134,4,8,fill=RED), extra=PIV, tr=T("angle",f"180-2*clamp({EOT},-15,15)"), name="eot_marker"))

    # focus
    Fo = [draw(ellipse(240,240,222,fill=BLACK,stroke=WHITE,thk=8), name="focus_dial"), big_marks(False),
          grp("focus_date", ptext(0,0,88,56,"%d",["[DAY]"],42,WHITE), 196,62,88,56, launch="CALENDAR")]

    # second-timezone block shared by both modes (label by option, time by expression)
    um = f"((({utc_min()}+{tz2_offset()})%1440+1440)%1440)"
    labels = "".join(f'<ListOption id="{i}">' + grp("tzl_"+i, ptext(0,0,140,20,l,[],14,GREY,"jost_medium",static=True), 0,0,140,20) + '</ListOption>' for i,l,_ in TZ2)
    tzb = f'<ListConfiguration id="tz2">{labels}</ListConfiguration>' + ptext(0,18,140,32,"%02d:%02d",[f"round(({um}-{um}%60)/60)", f"round({um}%60)"],21,WHITE)
    tz = grp("tzblock", tzb, 170, 266, 140, 52, extra=PIV,
             tr=T("y", f'{FOC}?312:266')+T("scaleX", f'{FOC}?1.8:1')+T("scaleY", f'{FOC}?1.8:1'))

    # hands (shared: scaled x2.8 in focus mode); BooleanConfiguration removes the seconds machinery completely
    def hands(sec):
        h  = draw(rect(234.5,194,11,60,fill=WHITE), extra=PIV, tr=T("angle","([HOUR_0_11]+[MINUTE]/60)*30"), name="hand_hour")
        h += draw(rect(236,168,8,86,fill=WHITE), extra=PIV, tr=T("angle","[MINUTE_SECOND]*6" if sec else "[MINUTE]*6"), name="hand_minute")
        if sec: h += draw(rect(238.5,166,3,94,fill=RED), extra=PIV, tr=T("angle","[SECOND]*6"), name="hand_second")
        h += draw(ellipse(240,240,8,fill=RED)+ellipse(240,240,2.6,fill=BLACK))
        return h
    hs = ('<BooleanConfiguration id="seconds"><BooleanOption id="TRUE">' + grp("hands_sec", hands(True)) + '</BooleanOption>'
          '<BooleanOption id="FALSE">' + grp("hands_nosec", hands(False)) + '</BooleanOption></BooleanConfiguration>')
    hg = grp("hands", hs, 0,0,480,480, extra=PIV, tr=T("scaleX", f'{FOC}?2.8:1')+T("scaleY", f'{FOC}?2.8:1'))

    # AOD
    sh_x = T("x", "round(3*cos(rad(30*[MINUTE])))"); sh_y = T("y", "round(3*sin(rad(30*[MINUTE])))")
    Am = [draw(ellipse(240,240,222,stroke=WHITE,thk=3.5)), big_marks(True), ptext(196,62,88,56,"%d",["[DAY]"],42,WHITE)]
    Am.append(draw(rect(240-15.5,110,31,170,stroke=WHITE,thk=3), extra=PIV, tr=T("angle","([HOUR_0_11]+[MINUTE]/60)*30")))
    Am.append(draw(rect(240-11,36,22,244,stroke=WHITE,thk=3), extra=PIV, tr=T("angle","[MINUTE]*6")))
    Am.append(draw(ellipse(240,240,8,fill=WHITE)+ellipse(240,240,2.6,fill=BLACK)))

    scene = list(S)
    scene.append(grp("interactive", grp("full", "".join(F), tr=T("alpha", ALPHA_FULL)) + grp("focus", "".join(Fo), tr=T("alpha", ALPHA_FOCUS)) + tz + hg, tr=AMB))
    for slot, ang, kind in ((1,240,"day"),(2,120,"night")):
        x,y = sat(ang)
        scene.append(f'<ComplicationSlot slotId="{slot}" name="sun_{kind}" x="{ii(x-44)}" y="{ii(y-44)}" width="88" height="88" supportedTypes="SHORT_TEXT" isCustomizable="FALSE">'
                     f'<DefaultProviderPolicy defaultSystemProvider="SUNRISE_SUNSET" defaultSystemProviderType="SHORT_TEXT"/>'
                     f'<BoundingOval x="0" y="0" width="88" height="88"/><Complication type="SHORT_TEXT">{sun_complication(f"S{slot}_", kind)}</Complication>{AMB}</ComplicationSlot>')
    x,y = sat(180)
    scene.append(f'<ComplicationSlot slotId="3" name="moon_tap" x="{ii(x-44)}" y="{ii(y-44)}" width="88" height="88" supportedTypes="SHORT_TEXT" isCustomizable="FALSE">'
                 f'<DefaultProviderPolicy defaultSystemProvider="SUNRISE_SUNSET" defaultSystemProviderType="SHORT_TEXT"/><BoundingOval x="0" y="0" width="88" height="88"/>'
                 f'<Complication type="SHORT_TEXT"><Group name="moon_tap_empty" x="0" y="0" width="1" height="1" alpha="0"/></Complication>{AMB}</ComplicationSlot>')
    scene.append(grp("ambient", "".join(Am), tr='<Variant mode="AMBIENT" target="alpha" value="230"/>'+sh_x+sh_y, extra='alpha="0"'))
    return "".join(scene)

def user_configs():
    u  = '<ListConfiguration id="mode" displayName="cfg_mode" screenReaderText="cfg_mode" icon="ic_mode" defaultValue="full">'
    u += '<ListOption id="full" displayName="mode_full" screenReaderText="mode_full" icon="ic_mode_full"/><ListOption id="focus" displayName="mode_focus" screenReaderText="mode_focus" icon="ic_mode_focus"/></ListConfiguration>'
    u += '<ColorConfiguration id="theme" displayName="cfg_theme" screenReaderText="cfg_theme" defaultValue="primary">'
    u += "".join(f'<ColorOption id="{i}" displayName="theme_{i}" screenReaderText="theme_{i}" colors="{y} {r} {b} {p}"/>' for i,_,y,r,b,p in THEMES) + '</ColorConfiguration>'
    u += f'<ListConfiguration id="city" displayName="cfg_city" screenReaderText="cfg_city" icon="ic_city" defaultValue="ekb">'
    u += "".join(f'<ListOption id="{i}" displayName="city_{i}" screenReaderText="city_{i}" icon="ic_city_{i}"/>' for i,_,_,_ in CITIES) + '</ListConfiguration>'
    u += '<ListConfiguration id="tz2" displayName="cfg_tz2" screenReaderText="cfg_tz2" icon="ic_tz" defaultValue="utc">'
    u += "".join(f'<ListOption id="{i}" displayName="tz_{i}" screenReaderText="tz_{i}" icon="ic_tz_{i}"/>' for i,_,_ in TZ2) + '</ListConfiguration>'
    u += '<BooleanConfiguration id="seconds" displayName="cfg_seconds" screenReaderText="cfg_seconds" icon="ic_seconds" defaultValue="TRUE"/>'
    return f'<UserConfigurations>{u}</UserConfigurations>'

def document():
    return ('<?xml version="1.0" encoding="utf-8"?>\n<WatchFace width="480" height="480" clipShape="CIRCLE">'
            '<Metadata key="CLOCK_TYPE" value="ANALOG"/><Metadata key="PREVIEW_TIME" value="10:08:32"/>'
            + user_configs() + '<Scene backgroundColor="#ff000000">' + build() + '</Scene></WatchFace>')

def strings(lang):
    ru = lang == "ru"
    d = {"app_name":"Bauhaus Perpetual","cfg_mode":"Режим" if ru else "Mode","mode_full":"Полный" if ru else "Full","mode_focus":"Фокус" if ru else "Focus",
         "cfg_theme":"Цвета" if ru else "Colors","cfg_city":"Город (восход/закат)" if ru else "City (sunrise/sunset)",
         "cfg_tz2":"Второе время" if ru else "Second time","cfg_seconds":"Секундная стрелка" if ru else "Seconds hand"}
    for t in THEMES: d[f"theme_{t[0]}"] = t[1]
    for i,en,rus,lat in CITIES: d[f"city_{i}"] = f"{rus if ru else en} · {lat:.1f}°"
    for i,l,_ in TZ2: d[f"tz_{i}"] = f"{l} · {TZ_PLACE[i][0 if ru else 1]}"
    return '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n' + "".join(f'    <string name="{k}">{W(v)}</string>\n' for k,v in d.items()) + '</resources>\n'

if __name__ == "__main__":
    os.makedirs("/home/claude/wf/out3", exist_ok=True)
    open("/home/claude/wf/out3/watchface.xml","w",encoding="utf-8").write(document())
    for lang,p in (("en","values"),("ru","values-ru")):
        os.makedirs(f"/home/claude/wf/out3/{p}", exist_ok=True); open(f"/home/claude/wf/out3/{p}/strings.xml","w",encoding="utf-8").write(strings(lang))
    print("ok", len(document()))
