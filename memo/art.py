"""Original Money Memo artwork, drawn in code: Singapore places, a small cast and props. Outline-free, warm, paper-cut feel.
Places:  street_rain, hdb, kopitiam, bank, home, table, mrt
People:  CAST below (mei, jay, auntie, uncle, siti, ravi). Moods: happy, sad, shock, think, calm. Poses: down, wave, shrug, hold, umbrella, point
Props for people: phone, cash, kopi, bag, card, bill
"""
import math, random
INK = "#3A2A2A"; PAPER = "#FFF6E3"; TOMATO = "#E8573F"; MUSTARD = "#F6B93B"; TEAL = "#2F8F83"; PEACH = "#FFD3A6"; LEAF = "#5B9A5A"; NIGHT = "#3B3760"; GROUND = "#D98A5B"
CAST = {
 "mei": dict(skin="#F3C7A0", hair="#3B2A2E", style="bob", top="#F6B93B", bot="#3F6E8C"),
 "jay": dict(skin="#DFA77C", hair="#2C2326", style="short", top="#4C9F9A", bot="#54446B", glasses=1),
 "auntie": dict(skin="#F0C29B", hair="#6B5A5C", style="perm", top="#D96C8A", bot="#5A4A6A"),
 "uncle": dict(skin="#D9A074", hair="#BDB5B0", style="thin", top="#F3EDE0", bot="#6B7A58", glasses=1),
 "siti": dict(skin="#DDA57B", hair="#7B5EA7", style="tudung", top="#8E6BBF", bot="#4B3B63"),
 "ravi": dict(skin="#A56B45", hair="#241B1D", style="side", top="#E8573F", bot="#33506B")}

def shade(c, k):
    r = [int(c[i:i+2], 16) for i in (1, 3, 5)]; return "#%02X%02X%02X" % tuple(max(0, min(255, int(v*k))) for v in r)

def prop(name):
    if name == "phone": return f'<g transform="rotate(8)"><rect x="-30" y="-58" width="60" height="112" rx="12" fill="{INK}"/><rect x="-23" y="-48" width="46" height="88" rx="5" fill="#BFE6DF"/><rect x="-15" y="-32" width="30" height="8" rx="4" fill="{TEAL}"/><rect x="-15" y="-16" width="22" height="8" rx="4" fill="#8CC9C0"/></g>'
    if name == "cash": return '<g>' + "".join(f'<rect x="-52" y="{-16-i*13}" width="104" height="17" rx="4" fill="{"#F2A7A0" if i%2 else "#E98B84"}"/><rect x="-10" y="{-16-i*13}" width="20" height="17" fill="{PAPER}"/>' for i in range(4)) + '</g>'
    if name == "kopi": return f'<g><path d="M-34 -50H34L26 14H-26Z" fill="{PAPER}"/><rect x="-32" y="-48" width="64" height="14" fill="#7A4A2E"/><path d="M34 -38q26 2 18 24q-6 14 -22 12" stroke="{PAPER}" stroke-width="10" fill="none"/><path d="M-24 -18q12 -12 24 0t24 0" stroke="{TEAL}" stroke-width="6" fill="none"/></g>'
    if name == "bag": return f'<g><path d="M-44 -30H44L54 62H-54Z" fill="{TOMATO}"/><path d="M-20 -30q0 -36 20 -36t20 36" stroke="{shade(TOMATO,.7)}" stroke-width="9" fill="none"/></g>'
    if name == "card": return f'<g transform="rotate(-10)"><rect x="-52" y="-34" width="104" height="68" rx="10" fill="{TEAL}"/><rect x="-40" y="-16" width="22" height="18" rx="4" fill="{MUSTARD}"/><rect x="-40" y="14" width="56" height="7" rx="3" fill="#BFE6DF"/></g>'
    if name == "bill": return f'<g transform="rotate(6)"><path d="M-40 -60H40V54l-13 -9l-13 9l-14 -9l-13 9l-14 -9l-13 9Z" fill="{PAPER}"/><rect x="-26" y="-44" width="52" height="10" fill="{TOMATO}"/><rect x="-26" y="-22" width="44" height="7" fill="#CDB9A0"/><rect x="-26" y="-6" width="52" height="7" fill="#CDB9A0"/><rect x="-26" y="10" width="36" height="7" fill="#CDB9A0"/></g>'
    return ""

def person(who, x, y, s=1.0, mood="happy", pose="down", hold=None, flip=False, wet=False):
    c = CAST[who]; sk, hr, top, bot = c["skin"], c["hair"], c["top"], c["bot"]; sk2 = shade(sk, .88); t2 = shade(top, .86); o = []
    arm = lambda p, col, hand: f'<path d="{p}" stroke="{col}" stroke-width="46" fill="none" stroke-linecap="round" stroke-linejoin="round"/><circle cx="{hand[0]}" cy="{hand[1]}" r="27" fill="{sk}"/>'
    o.append(f'<ellipse cx="0" cy="4" rx="150" ry="22" fill="{INK}" opacity=".18"/>')
    o.append(f'<path d="M-36 -230V-30M36 -230V-30" stroke="{bot}" stroke-width="66" stroke-linecap="round"/><path d="M-72 2q0 -34 36 -34h22V2ZM72 2q0 -34 -36 -34H14V2Z" fill="{PAPER if who!="uncle" else "#8A5A3C"}"/>')
    st = c["style"]
    back = {"bob": f'<path d="M-112 -560Q-118 -690 0 -690T112 -560V-470Q112 -440 80 -440H-80Q-112 -440 -112 -470Z" fill="{hr}"/>', "perm": "".join(f'<circle cx="{a}" cy="{b}" r="52" fill="{hr}"/>' for a, b in ((-82, -610), (-94, -550), (-76, -495), (82, -610), (94, -550), (76, -495), (-40, -660), (40, -660), (0, -672))), "tudung": f'<path d="M-118 -555Q-118 -692 0 -692T118 -555Q120 -470 150 -400Q70 -350 0 -352T-150 -400Q-120 -470 -118 -555Z" fill="{hr}"/>'}.get(st, "")
    L, R = (-84, -412), (84, -412)
    if pose == "down": al, ar = arm(f"M{L[0]} {L[1]}Q-128 -330 -116 -246", top, (-114, -232)), arm(f"M{R[0]} {R[1]}Q128 -330 116 -246", top, (114, -232)); H = (114, -232)
    elif pose == "wave": al, ar = arm(f"M{L[0]} {L[1]}Q-128 -330 -116 -246", top, (-114, -232)), f'<g data-a="wave" style="transform-origin:84px -412px">' + arm(f"M{R[0]} {R[1]}Q170 -420 176 -520", top, (178, -540)) + "</g>"; H = (178, -560)
    elif pose == "shrug": al, ar = arm(f"M{L[0]} {L[1]}L-150 -330L-196 -392", top, (-204, -404)), arm(f"M{R[0]} {R[1]}L150 -330L196 -392", top, (204, -404)); H = (204, -430)
    elif pose == "umbrella": al, ar = arm(f"M{L[0]} {L[1]}Q-128 -330 -116 -246", top, (-114, -232)), arm(f"M{R[0]} {R[1]}L136 -350L128 -430", top, (128, -446)); H = (128, -446)
    elif pose == "point": al, ar = arm(f"M{L[0]} {L[1]}Q-128 -330 -116 -246", top, (-114, -232)), arm(f"M{R[0]} {R[1]}L160 -440L226 -490", top, (236, -498)); H = (236, -498)
    else: al, ar = arm(f"M{L[0]} {L[1]}L-120 -320L-50 -300", top, (-40, -298)), arm(f"M{R[0]} {R[1]}L124 -320L150 -380", top, (152, -394)); H = (152, -412)
    if pose == "umbrella":
        o.append(f'<path d="M128 -446V-770" stroke="#8A5A3C" stroke-width="12"/><path d="M-210 -740Q-170 -960 60 -960Q290 -960 330 -740Q296 -772 262 -740Q228 -772 192 -740Q128 -780 60 -740Q0 -780 -70 -740Q-106 -772 -140 -740Q-176 -772 -210 -740Z" fill="{TOMATO}"/><path d="M60 -960Q-60 -900 -70 -740Q0 -780 60 -740Q128 -780 192 -740Q190 -900 60 -960Z" fill="{MUSTARD}"/><circle cx="60" cy="-964" r="12" fill="#8A5A3C"/>')
    o.append(back)
    o.append(f'<rect x="-28" y="-490" width="56" height="60" fill="{sk2}"/><path d="M-106 -396Q-104 -450 -44 -456H44Q104 -450 106 -396L92 -206Q0 -186 -92 -206Z" fill="{top}"/><path d="M-36 -456Q0 -412 36 -456Z" fill="{sk2}"/><path d="M40 -200Q70 -300 64 -452Q104 -440 106 -396L92 -206Q66 -200 40 -200Z" fill="{t2}" opacity=".6"/>')
    face = [f'<g data-a="head" style="transform-origin:0 -470px"><ellipse cx="-96" cy="-548" rx="17" ry="22" fill="{sk2}"/><ellipse cx="96" cy="-548" rx="17" ry="22" fill="{sk2}"/><path d="M-96 -570Q-96 -662 0 -662T96 -570Q98 -458 0 -456T-96 -570Z" fill="{sk}"/>']
    face.append({"bob": f'<path d="M-106 -548Q-112 -686 0 -686T106 -548Q96 -612 60 -628Q-20 -600 -84 -616Q-102 -590 -106 -548Z" fill="{hr}"/><rect x="58" y="-632" width="44" height="14" rx="7" fill="{TOMATO}" transform="rotate(24 80 -625)"/>', "short": f'<path d="M-104 -560Q-122 -690 -10 -696Q112 -700 106 -562Q92 -580 88 -612Q10 -596 -50 -632Q-84 -618 -90 -580Z" fill="{hr}"/>', "perm": f'<path d="M-98 -576Q-90 -660 0 -660T98 -576Q70 -628 0 -624T-98 -576Z" fill="{hr}"/>', "thin": f'<path d="M-104 -540Q-112 -600 -88 -630Q-84 -580 -92 -540ZM104 -540Q112 -600 88 -630Q84 -580 92 -540Z" fill="{hr}"/><path d="M-70 -648Q0 -684 70 -648" stroke="{hr}" stroke-width="10" fill="none" stroke-linecap="round"/>', "tudung": f'<path d="M-104 -560Q-108 -672 0 -672T104 -560Q104 -470 46 -440Q92 -500 86 -566Q78 -636 0 -636T-86 -566Q-92 -500 -46 -440Q-104 -470 -104 -560Z" fill="{shade(hr,.9)}"/>', "side": f'<path d="M-104 -562Q-116 -694 0 -694T106 -560Q94 -576 90 -606Q20 -650 -74 -606Q-90 -590 -104 -562Z" fill="{hr}"/>'}[st])
    br = {"happy": ("M-58 -594q20 -12 38 -2", "M58 -594q-20 -12 -38 -2"), "sad": ("M-60 -586q18 -18 38 -18", "M60 -586q-18 -18 -38 -18"), "shock": ("M-60 -606q20 -16 38 -4", "M60 -606q-20 -16 -38 -4"), "think": ("M-58 -590h36", "M58 -604q-20 -12 -38 0"), "calm": ("M-58 -594h36", "M58 -594h-36")}[mood]
    er = 15 if mood == "shock" else 10; face.append(f'<path d="{br[0]}{br[1]}" stroke="{shade(hr,.8) if st!="tudung" else INK}" stroke-width="9" fill="none" stroke-linecap="round"/>')
    face.append(f'<g data-a="blink" style="transform-origin:0 -556px"><ellipse cx="-40" cy="-556" rx="{er*.85}" ry="{er*1.15}" fill="{INK}"/><ellipse cx="40" cy="-556" rx="{er*.85}" ry="{er*1.15}" fill="{INK}"/><circle cx="-37" cy="-561" r="3.6" fill="#fff"/><circle cx="43" cy="-561" r="3.6" fill="#fff"/></g>')
    face.append(f'<ellipse cx="-62" cy="-524" rx="19" ry="11" fill="#EE7F6D" opacity=".42"/><ellipse cx="62" cy="-524" rx="19" ry="11" fill="#EE7F6D" opacity=".42"/><path d="M-6 -536q8 8 14 0" stroke="{shade(sk,.74)}" stroke-width="6" fill="none" stroke-linecap="round"/>')
    face.append({"happy": '<path d="M-30 -512Q0 -470 30 -512Z" fill="#8C2F33"/><path d="M-22 -508h44v8q-22 6 -44 0Z" fill="#fff"/>', "sad": f'<path d="M-24 -490q24 -22 48 0" stroke="{INK}" stroke-width="8" fill="none" stroke-linecap="round"/>', "shock": '<ellipse cx="0" cy="-496" rx="16" ry="21" fill="#8C2F33"/>', "think": f'<path d="M-16 -498q18 6 34 -6" stroke="{INK}" stroke-width="8" fill="none" stroke-linecap="round"/>', "calm": f'<path d="M-22 -502q22 16 44 0" stroke="{INK}" stroke-width="8" fill="none" stroke-linecap="round"/>'}[mood])
    if c.get("glasses"): face.append(f'<g stroke="{INK}" stroke-width="7" fill="rgba(255,255,255,.22)"><rect x="-72" y="-584" width="60" height="52" rx="20"/><rect x="12" y="-584" width="60" height="52" rx="20"/><path d="M-12 -562h24"/></g>')
    if wet: face.append('<g fill="#8FC4E8"><path d="M-84 -640q-14 22 0 30q14 -8 0 -30ZM74 -618q-12 20 0 28q12 -8 0 -28ZM-60 -476q-10 18 0 25q10 -7 0 -25Z"/></g>')
    o.append("".join(face) + "</g>"); o.append(al + ar)
    if hold and pose != "umbrella": o.append(f'<g transform="translate({H[0]} {H[1]-(34 if pose!="down" else -20)}){" scale(-1 1)" if flip else ""}">{prop(hold)}</g>')
    return f'<g transform="translate({x} {y}) scale({-s if flip else s} {s})"><g data-a="bob" data-ph="{x%7}">{"".join(o)}</g></g>'

def tree(x, y, s=1, c=LEAF): return f'<g transform="translate({x} {y}) scale({s})"><rect x="-13" y="-130" width="26" height="135" rx="8" fill="#8A5A3C"/><g data-a="sway" style="transform-origin:0 -100px"><circle cx="-52" cy="-170" r="68" fill="{shade(c,.9)}"/><circle cx="50" cy="-176" r="72" fill="{c}"/><circle cx="0" cy="-236" r="78" fill="{shade(c,1.1)}"/></g></g>'
def cloud(x, y, s=1, c="#FFF3E0", op=.9): return f'<g data-a="drift" opacity="{op}"><g transform="translate({x} {y}) scale({s})"><path d="M-120 30a46 46 0 0 1 20 -88a70 70 0 0 1 130 -20a56 56 0 0 1 90 50a34 34 0 0 1 0 58Z" fill="{c}"/></g></g>'
def block(x, y, w, h, c, lit="#FFE7B5", seed=1, laundry=True):
    r = random.Random(seed); n = max(2, int(w//74)); m = int(h//104); o = [f'<rect x="{x}" y="{y-h}" width="{w}" height="{h}" rx="10" fill="{c}"/><rect x="{x}" y="{y-h}" width="{w}" height="26" rx="10" fill="{shade(c,.82)}"/>']
    g = w/n
    for j in range(m):
        yy = y-h+50+j*104; o.append(f'<rect x="{x}" y="{yy+62}" width="{w}" height="12" fill="{shade(c,.86)}"/>')
        for i in range(n):
            xx = x+i*g+g*.2; o.append(f'<rect x="{xx:.0f}" y="{yy}" width="{g*.6:.0f}" height="48" rx="5" fill="{lit if r.random()<.6 else shade(c,.68)}"/>')
            if laundry and r.random() < .22: k = r.choice([TOMATO, TEAL, MUSTARD, PAPER, "#D96C8A"]); o.append(f'<path d="M{xx:.0f} {yy+56}h{g*.66:.0f}" stroke="#8A5A3C" stroke-width="5"/><rect x="{xx+4:.0f}" y="{yy+56}" width="19" height="30" fill="{k}"/><rect x="{xx+28:.0f}" y="{yy+56}" width="15" height="24" fill="{r.choice([PAPER,TEAL,MUSTARD])}"/>')
    return "".join(o)
def grad(i, *st): return f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1">' + "".join(f'<stop offset="{a}" stop-color="{c}"/>' for a, c in st) + "</linearGradient>"
def plant(x, y, s=1): return f'<g transform="translate({x} {y}) scale({s})"><g data-a="sway" style="transform-origin:0 -80px">' + "".join(f'<ellipse cx="0" cy="-150" rx="26" ry="92" fill="{shade(LEAF, .85+.1*(i%3))}" transform="rotate({a} 0 -70)"/>' for i, a in enumerate((-58, 52, -32, 30, -8, 10))) + f'</g><path d="M-56 -84H56L42 6H-42Z" fill="{TOMATO}"/><rect x="-62" y="-98" width="124" height="26" rx="8" fill="{shade(TOMATO,.88)}"/></g>'
def lamp(x, l, on=True): return f'<path d="M{x} 0V{l}" stroke="{INK}" stroke-width="7"/>' + (f'<path d="M{x-60} {l+50}L{x-300} {l+760}H{x+300}L{x+60} {l+50}Z" fill="#FFE9A8" opacity=".16"/>' if on else "") + f'<path d="M{x-76} {l+60}Q{x-70} {l} {x} {l}T{x+76} {l+60}Z" fill="{TEAL}"/><ellipse cx="{x}" cy="{l+60}" rx="44" ry="18" fill="#FFF0B8"/>'

_n = [0]
def place(p):
    """Returns (background, foreground) SVG. Ids are made unique, because several scenes share one page."""
    _n[0] += 1; b, f = _place(p); import re as _r
    for i in set(_r.findall(r'id="(\w+)"', b)): b = b.replace(f'id="{i}"', f'id="{i}_{_n[0]}"').replace(f"url(#{i})", f"url(#{i}_{_n[0]})")
    return b, f

def _place(p):
    if p == "street_rain":
        rnd = random.Random(4); s = [f'<defs>{grad("g1",(0,"#6A5E8C"),(.45,"#C98A8C"),(.75,"#F3B384"))}</defs><rect width="1080" height="1920" fill="url(#g1)"/>', block(-60, 1250, 250, 640, "#8A7394", seed=3, laundry=False), block(900, 1250, 260, 720, "#8A7394", seed=5, laundry=False), cloud(240, 330, 1.5, "#83759F"), cloud(820, 250, 1.8, "#786A96")]
        s.append(f'<rect x="170" y="700" width="740" height="570" fill="#F3DDBB"/><path d="M130 712L540 520L950 712Z" fill="#E4C193"/><path d="M230 690L540 548L850 690Z" fill="#F3DDBB"/><circle cx="540" cy="640" r="36" fill="{MUSTARD}"/>')
        s += [f'<rect x="{x}" y="730" width="54" height="530" fill="#FFF0D6"/><rect x="{x+36}" y="730" width="18" height="530" fill="#E0C49D"/>' for x in (200, 330, 696, 826)]
        s.append(f'<rect x="410" y="800" width="260" height="460" fill="#8A7480"/>' + "".join(f'<rect x="410" y="{800+i*34}" width="260" height="6" fill="#75616E"/>' for i in range(14)) + f'<g transform="rotate(-4 540 940)"><rect x="436" y="890" width="208" height="92" rx="10" fill="{TOMATO}"/><text x="540" y="956" text-anchor="middle" font-family="Baloo" font-weight="800" font-size="56" fill="{PAPER}">CLOSED</text></g>')
        s.append(f'<rect y="1255" width="1080" height="665" fill="#B87A66"/><rect y="1255" width="1080" height="26" fill="#9C6558"/><g fill="#F9CFA0" opacity=".28"><ellipse cx="300" cy="1560" rx="230" ry="26"/><ellipse cx="840" cy="1640" rx="200" ry="22"/></g>')
        front = '<g data-a="rain" stroke="#DCEBFA" stroke-width="5" stroke-linecap="round" opacity=".55">' + "".join(f'<path d="M{rnd.randint(0,1160)} {rnd.randint(-1920,1920)}l-16 62"/>' for _ in range(150)) + "</g>"; return "".join(s), front
    if p == "hdb":
        return f'<defs>{grad("g2",(0,"#FFC58F"),(.5,"#FFE0B5"),(1,"#FFEFD6"))}</defs><rect width="1080" height="1920" fill="url(#g2)"/><circle cx="820" cy="520" r="130" fill="#FFF3C9"/>' + cloud(260, 420, 1.3) + cloud(880, 680, .9) + block(-40, 1260, 330, 820, "#F2A58B", seed=2) + block(330, 1260, 300, 640, "#F7D08A", seed=7) + block(680, 1260, 440, 760, "#8CC3B2", seed=9) + tree(120, 1300, 1.1) + tree(980, 1310, 1.25, "#6CA85F") + f'<rect y="1270" width="1080" height="650" fill="#E9B57F"/><path d="M0 1270H1080V1330Q540 1300 0 1340Z" fill="#8DB56A"/><g stroke="#D79F68" stroke-width="6"><path d="M0 1480H1080M0 1660H1080M260 1340L120 1920M540 1330V1920M820 1340L960 1920"/></g>', ""
    if p == "kopitiam":
        s = f'<rect width="1080" height="1920" fill="#FBE3BC"/><rect y="860" width="1080" height="400" fill="#7DB5A4"/>' + "".join(f'<rect x="{i*90+4}" y="{870+j*96}" width="82" height="88" rx="6" fill="{["#8CC3B2","#84BBAA"][(i+j)%2]}"/>' for i in range(12) for j in range(4))
        s += f'<rect x="70" y="560" width="400" height="18" rx="6" fill="#8A5A3C"/>' + "".join(f'<path d="M{x} {500}h54l-8 60h-38Z" fill="{c}"/>' for x, c in ((96, PAPER), (170, TOMATO), (244, PAPER), (318, TEAL), (392, PAPER))) + f'<rect x="620" y="440" width="380" height="330" rx="14" fill="#8A5A3C"/><rect x="640" y="460" width="340" height="290" rx="8" fill="#FFE9C4"/><g fill="#C98B5E">' + "".join(f'<rect x="670" y="{490+i*52}" width="{170-(i%3)*26}" height="18" rx="6"/><circle cx="930" cy="{499+i*52}" r="15" fill="{[TOMATO,MUSTARD,TEAL][i%3]}"/>' for i in range(5)) + "</g>"
        s += lamp(250, 250) + lamp(820, 200) + f'<rect y="1250" width="1080" height="670" fill="#D98A5B"/>' + "".join(f'<path d="M{540+(i-6)*150} 1250L{540+(i-6)*330} 1920" stroke="#C67747" stroke-width="6"/>' for i in range(13)) + "".join(f'<path d="M0 {y}H1080" stroke="#C67747" stroke-width="6"/>' for y in (1330, 1440, 1590, 1780)); return s, ""
    if p == "bank":
        return f'<defs>{grad("g4",(0,"#FFE8C7"),(1,"#F7C99A"))}</defs><rect width="1080" height="1920" fill="url(#g4)"/>' + "".join(f'<path d="M{x} 1250V640a130 130 0 0 1 260 0V1250Z" fill="#FFF4DD"/><path d="M{x+30} 1250V650a100 100 0 0 1 200 0V1250Z" fill="#BFE0D6"/>' for x in (60, 410, 760)) + f'<rect y="1000" width="1080" height="260" fill="#B46A45"/><rect y="976" width="1080" height="40" rx="8" fill="#8A4B32"/>' + "".join(f'<rect x="{40+i*260}" y="1050" width="220" height="170" rx="12" fill="#C67A52"/>' for i in range(4)) + plant(980, 1290, 1.2) + f'<rect y="1250" width="1080" height="670" fill="#E7B98A"/><path d="M180 1920L380 1250H700L900 1920Z" fill="#D9604B"/><path d="M230 1920L410 1250H430L260 1920ZM850 1920L670 1250H650L820 1920Z" fill="{MUSTARD}"/>', ""
    if p == "home":
        return f'<rect width="1080" height="1920" fill="#E9A98A"/><rect y="1180" width="1080" height="80" fill="#D08B6C"/><rect x="110" y="430" width="520" height="560" rx="18" fill="#8A5A3C"/><rect x="134" y="454" width="472" height="512" rx="8" fill="{NIGHT}"/><svg x="134" y="454" width="472" height="512" viewBox="0 0 472 512"><circle cx="380" cy="90" r="40" fill="#FFF0C2"/>' + block(20, 520, 180, 330, "#5A5488", lit="#FFD77F", seed=3, laundry=False) + block(230, 520, 220, 250, "#4E487A", lit="#FFD77F", seed=8, laundry=False) + f'</svg><path d="M134 454h80q10 260 -50 512h-30ZM606 454h-80q-10 260 50 512h30Z" fill="{MUSTARD}"/><path d="M370 454V966" stroke="#8A5A3C" stroke-width="14"/>' + f'<circle cx="860" cy="640" r="300" fill="#FFE9A8" opacity=".25"/><path d="M860 1250V700" stroke="#6B4632" stroke-width="16"/><path d="M760 720L800 560H920L960 720Z" fill="#FFF0C2"/>' + plant(1000, 1270, 1.15) + f'<rect y="1250" width="1080" height="670" fill="#B9714E"/>' + "".join(f'<path d="M0 {y}H1080" stroke="#A5613F" stroke-width="6"/>' for y in (1360, 1500, 1680)) + f'<ellipse cx="540" cy="1420" rx="500" ry="120" fill="#F3DDBB"/><ellipse cx="540" cy="1420" rx="430" ry="98" fill="#E7C694"/>', ""
    if p == "mrt":
        return f'<rect width="1080" height="1920" fill="#F7E3C4"/><rect y="520" width="1080" height="470" fill="#EFC999"/>' + "".join(f'<rect x="{40+i*350}" y="560" width="300" height="330" rx="40" fill="#BFE0D6"/><svg x="{40+i*350}" y="560" width="300" height="330" viewBox="0 0 300 330">' + block(20, 340, 110, 200, "#F2A58B", seed=i+2, laundry=False) + block(160, 340, 120, 140, "#F7D08A", seed=i+6, laundry=False) + "</svg>" for i in range(3)) + f'<rect y="990" width="1080" height="200" fill="{TOMATO}"/><rect y="990" width="1080" height="44" rx="20" fill="#F07A62"/><rect y="400" width="1080" height="20" fill="#B9A08A"/>' + "".join(f'<path d="M{110+i*215} 420v64" stroke="#8A5A3C" stroke-width="9"/><circle cx="{110+i*215}" cy="514" r="32" fill="none" stroke="{MUSTARD}" stroke-width="13" data-a="sway" style="transform-origin:{110+i*215}px 420px"/>' for i in range(5)) + '<rect y="1190" width="1080" height="730" fill="#CFA37E"/><rect y="1190" width="1080" height="40" fill="#B58A66"/>', ""
    # table: kopitiam marble table from above
    r = random.Random(2); s = '<rect width="1080" height="1920" fill="#D98A5B"/>' + "".join(f'<rect x="{i*180}" y="{j*180}" width="180" height="180" fill="{["#D98A5B","#CF7E50"][(i+j)%2]}"/>' for i in range(6) for j in range(11))
    s += f'<circle cx="80" cy="1800" r="190" fill="{shade(TOMATO,.8)}"/><circle cx="80" cy="1784" r="190" fill="{TOMATO}"/><circle cx="1010" cy="110" r="190" fill="{shade(TEAL,.8)}"/><circle cx="1010" cy="94" r="190" fill="{TEAL}"/><ellipse cx="540" cy="975" rx="690" ry="860" fill="#7A4A2E" opacity=".35"/><ellipse cx="540" cy="945" rx="680" ry="850" fill="#8A5A3C"/><ellipse cx="540" cy="940" rx="646" ry="816" fill="#7DB5A4"/>'
    s += '<g>' ; cols = ["#FFF6E3", MUSTARD, TOMATO, "#3B7F78", "#FFD3A6"]
    for _ in range(190):
        t = r.random()*6.283; q = math.sqrt(r.random())*.96; x = 540+640*q*math.cos(t); y = 940+810*q*math.sin(t); k = r.randint(7, 17); a = r.randint(0, 180)
        s += f'<path d="M0 {-k}L{k} {-k*.2:.0f}L{k*.5:.0f} {k}L{-k*.8:.0f} {k*.5:.0f}Z" transform="translate({x:.0f} {y:.0f}) rotate({a})" fill="{r.choice(cols)}" opacity=".62"/>'
    return s + "</g>" + cup(930, 1650) + toast(150, 1640), ""

def cup(x, y): return f'<g transform="translate({x} {y})"><ellipse cx="8" cy="14" rx="138" ry="138" fill="{INK}" opacity=".14"/><circle r="134" fill="#FFFDF6"/><circle r="100" fill="#EFE3CF"/><circle r="84" fill="#FFFDF6"/><circle r="70" fill="#7A4A2E"/><path d="M-36 -18q30 -34 66 -10" stroke="#A56B45" stroke-width="9" fill="none" stroke-linecap="round"/><path d="M80 -16q44 -6 44 18t-44 18" stroke="#FFFDF6" stroke-width="20" fill="none"/><g data-a="steam" stroke="#fff" stroke-width="12" fill="none" stroke-linecap="round" opacity=".7"><path d="M-20 -30q-20 -36 0 -66t0 -66"/><path d="M24 -36q-20 -36 0 -66t0 -60"/></g></g>'
def toast(x, y): return f'<g transform="translate({x} {y}) rotate(-12)"><ellipse cx="6" cy="12" rx="150" ry="112" fill="{INK}" opacity=".14"/><ellipse rx="146" ry="108" fill="#FFFDF6"/><ellipse rx="112" ry="78" fill="#F3E4CB"/><rect x="-80" y="-46" width="76" height="92" rx="10" fill="#C98142"/><rect x="-72" y="-38" width="60" height="76" rx="6" fill="#E3A35F"/><rect x="6" y="-46" width="76" height="92" rx="10" fill="#C98142"/><rect x="14" y="-38" width="60" height="76" rx="6" fill="#E3A35F"/><rect x="26" y="-16" width="34" height="26" rx="4" fill="#FFE58F"/></g>'
def pile(x, y, n, c="#E98B84", w=230, ghost=0):
    """Stack of n note bundles; the top `ghost` of them are faded (not covered)."""
    o = []
    for i in range(n):
        yy = y-i*50; f = i >= n-ghost; o.append(f'<g data-pop="{i}" opacity="{.34 if f else 1}"><path d="M{x-w/2} {yy-30}l26 -20h{w}l-26 20Z" fill="{shade(c,1.14)}"/><rect x="{x-w/2}" y="{yy-30}" width="{w}" height="44" rx="4" fill="{c}"/><path d="M{x+w/2} {yy-30}l26 -20v42l-26 22Z" fill="{shade(c,.8)}"/><rect x="{x-24}" y="{yy-30}" width="48" height="44" fill="{PAPER}"/><path d="M{x-24} {yy-30}l26 -20h48l-26 20Z" fill="#fff"/></g>')
    return f'<ellipse cx="{x+10}" cy="{y+12}" rx="{w*.66}" ry="20" fill="{INK}" opacity=".16"/>' + "".join(o)
