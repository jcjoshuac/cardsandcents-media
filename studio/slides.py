import json, os, datetime

ROOT = os.environ.get("STUDIO_OUT") or "/mnt/user-data/outputs/artifacts/b10a279b-9214-41a6-bebd-690be8ac79b2"
PROJ = os.path.join(ROOT, "project")
os.makedirs(PROJ, exist_ok=True)

INK = "#0F2A22"; PAPER = "#F4F7F5"; GREEN = "#1F8A5B"; GOLD = "#F2B544"
MUTED = "#4B5B55"; MUTED_D = "#A8BDB4"; LINE = "#DCE3DF"; LINE_D = "#2A4A3F"; CARD = "#16352B"
PUFFER = ""
DENIM = ""
HD = "font-family:'Space Grotesk', Inter, sans-serif"
HANDLE = "@cardsandcents.sg"

def page(title, inner, w=1080, h=1350):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&amp;family=Space+Grotesk:wght@500;700&amp;display=swap" rel="stylesheet">
<style>
body{{margin:0}}
a{{color:#0F2A22}}a:hover{{color:#000000}}
</style>
</helmet>
{inner}
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{w},"height":{h}}}}}'>
class Component extends DCLogic {{
renderVals() {{
return {{}};
}}
}}
</script>
</body>
</html>
"""

def brand(dark):
    c = "#FFFFFF" if dark else INK
    return (f'<div style="display:flex;align-items:center;gap:14px">'
            f'<div style="width:24px;height:24px;background:{GOLD};border-radius:50%"></div>'
            f'<div style="{HD};font-weight:700;font-size:24px;letter-spacing:4px;color:{c}">CARDS &amp; CENTS</div></div>')

def kicker(text, dark):
    c = GOLD if dark else GREEN
    return (f'<div style="{HD};font-weight:700;font-size:22px;letter-spacing:3px;color:{c};'
            f'border:2px solid {c};border-radius:999px;padding:10px 20px">{text}</div>')

def header(k, dark):
    return f'<div style="display:flex;justify-content:space-between;align-items:center">{brand(dark)}{kicker(k, dark)}</div>'

def footer(i, n, dark):
    c = MUTED_D if dark else MUTED
    return (f'<div style="display:flex;justify-content:space-between;align-items:center;font-size:24px;font-weight:500;color:{c}">'
            f'<div>{HANDLE}</div><div>{i} / {n}</div></div>')

def frame(k, i, n, main, dark=False):
    bg = INK if dark else PAPER; fg = "#FFFFFF" if dark else INK
    return (f'<div style="width:1080px;height:1350px;box-sizing:border-box;padding:80px 88px;background:{bg};color:{fg};'
            f'font-family:Inter, system-ui, sans-serif;display:flex;flex-direction:column;gap:40px;overflow:hidden">'
            f'{header(k, dark)}'
            f'<div style="flex-grow:1;display:flex;flex-direction:column;justify-content:center;gap:36px">{main}</div>'
            f'{footer(i, n, dark)}</div>')

def h(text, size=72, color=None):
    c = f"color:{color};" if color else ""
    return f'<h2 style="margin:0;{HD};font-weight:700;font-size:{size}px;line-height:1.05;letter-spacing:-1px;{c}">{text}</h2>'

def p(text, size=34, color=None, weight=400):
    c = f"color:{color};" if color else ""
    return f'<p style="margin:0;font-size:{size}px;line-height:1.4;font-weight:{weight};{c}">{text}</p>'

def gold(t): return f'<span style="color:{GOLD}">{t}</span>'
def mark(t): return f'<span style="background:{GOLD};color:{INK};padding:0 10px;border-radius:6px">{t}</span>'

def rows(items, dark=False, badge=None):
    line = LINE_D if dark else LINE
    out = []
    for idx, (a, b) in enumerate(items, 1):
        lab = badge[idx - 1] if badge else str(idx)
        w = 150 if badge else 60
        bd = (f'<div style="{HD};font-weight:700;font-size:{32 if badge else 30}px;min-width:{w}px;height:60px;flex-shrink:0;border-radius:{14 if badge else 30}px;'
              f'background:{GOLD};color:{INK};display:flex;align-items:center;justify-content:center;padding:0 12px;box-sizing:border-box">{lab}</div>')
        sub = f'<div style="font-size:28px;line-height:1.4;color:{MUTED_D if dark else MUTED};margin-top:6px">{b}</div>' if b else ""
        out.append(f'<div style="display:flex;gap:28px;align-items:flex-start;padding:24px 0;border-top:2px solid {line}">{bd}'
                   f'<div><div style="font-size:36px;font-weight:600;line-height:1.3">{a}</div>{sub}</div></div>')
    return '<div style="display:flex;flex-direction:column">' + "".join(out) + "</div>"

def tile(label, big, sub, on=False):
    bg = GOLD if on else "#FFFFFF"; bd = GOLD if on else LINE
    return (f'<div style="background:{bg};border:2px solid {bd};border-radius:28px;padding:32px;display:flex;flex-direction:column;gap:10px">'
            f'<div style="font-size:24px;font-weight:700;letter-spacing:2px;color:{INK if on else MUTED}">{label}</div>'
            f'<div style="{HD};font-weight:700;font-size:58px;line-height:1">{big}</div>'
            f'<div style="font-size:26px;line-height:1.35;color:{INK if on else MUTED}">{sub}</div></div>')

CONTACTLESS = ('<svg aria-hidden="true" width="56" height="56" viewBox="0 0 24 24" fill="none" stroke="#E9F2EE" stroke-width="1.6" stroke-linecap="round">'
               '<path d="M8 8.5a5 5 0 0 1 0 7"/><path d="M11.5 6a8.5 8.5 0 0 1 0 12"/><path d="M15 3.5a12 12 0 0 1 0 17"/></svg>')

def card_illustration(name, w=600):
    hh = int(w * 0.63)
    return (f'<div style="display:flex;flex-direction:column;align-items:center;gap:14px">'
            f'<div style="width:{w}px;height:{hh}px;border-radius:30px;background:{CARD};border:2px solid {LINE_D};box-sizing:border-box;padding:40px;display:flex;flex-direction:column;justify-content:space-between">'
            f'<div style="display:flex;justify-content:space-between;align-items:center">'
            f'<div style="width:84px;height:62px;border-radius:12px;background:{GOLD}"></div>{CONTACTLESS}</div>'
            f'<div style="{HD};font-weight:700;font-size:40px;color:#FFFFFF">{name}</div></div>'
            f'<div style="font-size:20px;color:{MUTED_D};letter-spacing:1px">Illustration, not the actual card design</div></div>')

def pill(t, on):
    return (f'<div style="{HD};font-weight:700;font-size:26px;letter-spacing:2px;padding:12px 22px;border-radius:999px;'
            f'background:{GOLD if on else "transparent"};color:{INK if on else GOLD};border:2px solid {GOLD}">{t}</div>')

def mini_card(label, rot, x, y, bg, align="left"):
    return (f'<div style="position:absolute;left:{x}px;top:{y}px;width:440px;height:277px;border-radius:24px;background:{bg};'
            f'border:2px solid {LINE_D};box-sizing:border-box;padding:30px;display:flex;flex-direction:column;justify-content:space-between;'
            f'transform:rotate({rot}deg);box-shadow:0 24px 48px rgba(0,0,0,0.35)">'
            f'<div style="display:flex;justify-content:space-between;align-items:center"><div style="width:64px;height:48px;border-radius:10px;background:{GOLD}"></div>{CONTACTLESS}</div>'
            f'<div style="{HD};font-weight:700;font-size:34px;color:#FFFFFF;text-align:{align}">{label}</div></div>')

def card_fan():
    return ('<div style="position:relative;width:904px;height:420px;margin:0 auto">'
            + mini_card("Cashback", -10, 20, 70, "#1A4033") + mini_card("Rewards", 9, 444, 70, "#1A4033", "right")
            + mini_card("Miles", 0, 232, 20, CARD) + '</div>')

def type_cover(k, head, sub):
    return (f'<div style="width:1080px;height:1350px;position:relative;background:{INK};color:#FFFFFF;font-family:Inter, system-ui, sans-serif;overflow:hidden;'
            f'box-sizing:border-box;padding:72px 88px;display:flex;flex-direction:column;gap:28px">'
            f'<div style="display:flex;justify-content:space-between;align-items:center">{brand(True)}{kicker(k, True)}</div>'
            f'<div style="margin-top:40px">{card_fan()}</div>'
            f'{h(head, 84)}'
            f'<div style="display:flex;justify-content:space-between;align-items:flex-end;margin-top:auto">'
            f'{p(sub, 32, MUTED_D)}<div style="{HD};font-weight:700;font-size:30px;color:{GOLD};white-space:nowrap">Swipe &#8594;</div></div>'
            f'</div>')

slides = {}
def add(path, title, inner, w=1080, hh=1350):
    slides[path] = (title, page(title, inner, w, hh), w, hh)

def photo_cover(img, pos, k, head, sub):
    return (f'<div style="width:1080px;height:1350px;position:relative;background:{INK};color:#FFFFFF;font-family:Inter, system-ui, sans-serif;overflow:hidden;display:flex;flex-direction:column">'
            f'<img src="{img}" alt="" style="width:1080px;height:700px;object-fit:cover;object-position:{pos};display:block">'
            f'<div style="position:absolute;left:56px;top:56px;background:{INK};border-radius:12px;padding:14px 20px">{brand(True)}</div>'
            f'<div style="flex-grow:1;box-sizing:border-box;padding:52px 88px 68px;display:flex;flex-direction:column;gap:22px">'
            f'<div style="display:flex">{kicker(k, True)}</div>{h(head, 76)}'
            f'<div style="display:flex;justify-content:space-between;align-items:flex-end;margin-top:auto">'
            f'{p(sub, 32, MUTED_D)}<div style="{HD};font-weight:700;font-size:30px;color:{GOLD};white-space:nowrap">Swipe &#8594;</div></div>'
            f'</div></div>')

# ---------- Intro ----------
n = 6; K = "HELLO, SINGAPORE"
add("Intro-01.dc.html", "Intro cover",
    type_cover(K, f"Every credit card in Singapore, {gold('explained.')}", "One card per post. Starting now."))
add("Intro-02.dc.html", "Intro who I am", frame(K, 2, n,
    h("Quick intro") + rows([
        ("Late 20s, Singaporean", "Working full-time"),
        ("Sorting out my money from scratch", "Cards, savings and budgeting"),
        ("Goal: financial independence", "Sharing everything I learn along the way, for education"),
    ])))
chipx = lambda t: f'<div style="background:#FFFFFF;border:2px solid {LINE};border-radius:999px;padding:18px 28px;font-size:32px;font-weight:600">{t}</div>'
add("Intro-03.dc.html", "Intro what I found", frame(K, 3, n,
    h("What I found: dozens of cards, each with its own") +
    '<div style="display:flex;flex-wrap:wrap;gap:16px">' + chipx("bonus caps") + chipx("minimum spends") + chipx("excluded categories") +
    chipx("calendar vs statement months") + chipx("annual fee waivers") + chipx("points expiry") + "</div>" +
    p("Most comparisons stop at the headline rate. The fine print is where the money is.", 36, MUTED, 500)))
plan = lambda t, d: (f'<div style="background:#FFFFFF;border:2px solid {LINE};border-radius:28px;padding:32px 36px;display:flex;flex-direction:column;gap:10px">'
                     f'<div style="{HD};font-weight:700;font-size:44px">{t}</div><div style="font-size:30px;line-height:1.4;color:{MUTED}">{d}</div></div>')
add("Intro-04.dc.html", "Intro the plan", frame(K, 4, n,
    h("So here's the plan") +
    plan("1 &#183; The Card Files", "One card per post, same 8 slides every time: earn rates, fine print, fees, redemption, verdict") +
    plan("2 &#183; Card strategy", "Miles vs cashback, and which card for which spend") +
    plan("3 &#183; Beyond cards", "Savings, budgeting, CPF: the road to financial independence")))
add("Intro-05.dc.html", "Intro house rules", frame(K, 5, n,
    h("House rules", 72, GOLD) + rows([
        ("The maths, shown", None), ("Sources, linked", None), ("Every post dated", None),
        ("Education, not financial advice", None), ("No sponsors, no affiliate links", None)], dark=True), dark=True))
add("Intro-06.dc.html", "Intro call to action",
    f'<div style="width:1080px;height:1350px;position:relative;background:{INK};color:#FFFFFF;font-family:Inter, system-ui, sans-serif;overflow:hidden;display:flex;flex-direction:column">'
    f'<div style="flex-grow:1;box-sizing:border-box;padding:72px 88px 72px;display:flex;flex-direction:column;gap:28px">'
    f'<div style="display:flex;justify-content:space-between;align-items:center">{brand(True)}{kicker(K, True)}</div>'
    f'<div style="margin-top:80px;display:flex;justify-content:center">' + card_illustration("Your card here?") + '</div>'
    + h(f"Which card should I do {gold('first?')}", 84) +
    p("Comment below, and follow for the full series.", 34, MUTED_D) +
    f'<div style="margin-top:auto">{footer(6, 6, True)}</div></div></div>')

# ---------- HSBC Revolution ----------
n = 8; K = "THE CARD FILES #1"
add("HSBC-Revolution-01.dc.html", "HSBC Revolution cover", frame(K, 1, n,
    '<div style="display:flex;justify-content:center">' + card_illustration("HSBC Revolution") + "</div>" +
    h("HSBC Revolution", 88) +
    p(f"4 mpd on online &amp; contactless. {gold('No annual fee.')}", 38, "#FFFFFF", 600) +
    '<div style="display:flex;gap:16px;align-items:center">' + pill("MILES", True) + pill("S$0 FEE", False) +
    f'<div style="{HD};font-weight:700;font-size:30px;color:{GOLD};margin-left:auto">Swipe &#8594;</div></div>', dark=True))
add("HSBC-Revolution-02.dc.html", "HSBC Revolution at a glance", frame(K, 2, n,
    h("At a glance") +
    '<div style="display:grid;grid-template-columns:repeat(2, minmax(0, 1fr));gap:24px">' +
    tile("ANNUAL FEE", "S$0", "Free for life, supplementary cards too", True) +
    tile("MIN INCOME", "S$65,000", "S$30,000 if you keep S$50,000 with HSBC") +
    tile("BONUS RATE", "4 mpd", "Online &amp; contactless, capped monthly") +
    tile("NETWORK", "Visa", "Visa Signature since April 2026") + "</div>" +
    p("<b>Best for:</b> dining out, online shopping and tapping, up to S$1,000 a month.", 32, MUTED)))
add("HSBC-Revolution-03.dc.html", "HSBC Revolution how you earn", frame(K, 3, n,
    h("How you earn") + rows([
        ("Online &amp; contactless", "Dining, shopping, travel, taxis and memberships"),
        ("Same spend, enhanced", "If you keep S$50,000 in an HSBC Everyday Global Account"),
        ("Everything else", "Plus anything outside the bonus list"),
    ], badge=["4 mpd", "8 mpd", "0.4 mpd"]) +
    f'<div style="background:#FFFFFF;border:2px solid {LINE};border-radius:24px;padding:28px 32px;font-size:28px;line-height:1.4;color:{MUTED}">'
    f'Miles shown at 2.5:1 partners like Asia Miles. <b style="color:{INK}">KrisFlyer converts at 3:1, so it\'s 3.33 mpd.</b></div>'))
add("HSBC-Revolution-04.dc.html", "HSBC Revolution fine print", frame(K, 4, n,
    h("The fine print") + rows([
        ("Bonus cap: S$1,000 a calendar month", "9,000 bonus points. Spend above it earns 0.4 mpd"),
        ("No minimum spend", None),
        ("In store, tap only", "Inserting or swiping your card earns 0.4 mpd"),
        ("No bonus on", "Supermarkets, fast food, travel agencies and booking sites, SimplyGo, petrol"),
        ("Bonus points arrive late", "Credited by the end of the following month"),
    ])))
add("HSBC-Revolution-05.dc.html", "HSBC Revolution annual fee", frame(K, 5, n,
    h("Annual fee") +
    f'<div style="{HD};font-weight:700;font-size:200px;line-height:1;color:{GOLD}">S$0</div>' +
    p("No waiver call needed. Your card and up to 5 supplementary cards are free for life.", 38, "#FFFFFF", 500) +
    f'<div style="border:2px solid {LINE_D};border-radius:24px;padding:28px 32px;display:flex;flex-direction:column;gap:12px">'
    f'<div style="font-size:24px;font-weight:700;letter-spacing:2px;color:{GOLD}">COSTS TO KNOW</div>'
    f'<div style="font-size:30px;line-height:1.4">27.8% p.a. interest if you don\'t pay in full</div>'
    f'<div style="font-size:30px;line-height:1.4">3.25% fee on foreign currency spend</div></div>', dark=True))
rr = lambda a, b, c, on=False: (f'<div style="display:grid;grid-template-columns:repeat(3, minmax(0, 1fr));border-top:2px solid {LINE};{"background:#FDF3DC;" if on else ""}">'
                                 f'<div style="padding:22px 24px;font-size:28px;line-height:1.35;font-weight:600">{a}</div>'
                                 f'<div style="padding:22px 24px;font-size:28px">{b}</div><div style="padding:22px 24px;font-size:28px;font-weight:700">{c}</div></div>')
add("HSBC-Revolution-06.dc.html", "HSBC Revolution redeeming", frame(K, 6, n,
    h("Redeeming") +
    f'<div style="background:#FFFFFF;border:2px solid {LINE};border-radius:24px;overflow:hidden">'
    f'<div style="display:grid;grid-template-columns:repeat(3, minmax(0, 1fr));font-size:24px;font-weight:700;letter-spacing:2px;color:{MUTED}">'
    f'<div style="padding:20px 24px">PARTNER</div><div style="padding:20px 24px">POINTS : MILES</div><div style="padding:20px 24px">EARN RATE</div></div>'
    + rr("Asia Miles, BA Avios, Flying Blue, Qantas", "2.5 : 1", "4 mpd", True) + rr("KrisFlyer", "3 : 1", "3.33 mpd") + "</div>" +
    rows([("No conversion fee, for now", None), ("Points expire after 37 months", None),
          ("Minimum transfer: 25,000 points", "That's 10,000 miles at 2.5:1"), ("Points pool across HSBC cards", None)])))
col = lambda t, items, on: (f'<div style="flex:1;border-radius:28px;padding:34px;display:flex;flex-direction:column;gap:20px;'
                            f'background:{GOLD if on else "#FFFFFF"};border:2px solid {GOLD if on else LINE}">'
                            f'<div style="{HD};font-weight:700;font-size:44px">{t}</div>' +
                            "".join(f'<div style="font-size:29px;line-height:1.4;padding-top:16px;border-top:2px solid {INK if on else LINE}">{x}</div>' for x in items) + "</div>")
add("HSBC-Revolution-07.dc.html", "HSBC Revolution good fit or skip", frame(K, 7, n,
    h("Good fit, or skip?") +
    '<div style="display:flex;gap:24px;align-items:stretch">' +
    col("Good fit if", ["You spend up to S$1,000 a month online or by tapping", "You want miles with no annual fee", "You collect Asia Miles or other 2.5:1 partners"], True) +
    col("Skip if", ["You earn under S$65,000 and don't bank with HSBC", "Most of your spend is groceries, petrol or transport", "You only collect KrisFlyer and want the top rate"], False) + "</div>"))
add("HSBC-Revolution-08.dc.html", "HSBC Revolution verdict", frame(K, 8, n,
    p("THE VERDICT", 26, GOLD, 700) +
    h("A no-fee card that earns 4 mpd on everyday taps and online spend, as long as you stay under the S$1,000 cap.", 62) +
    p(f"Send this to {gold('the friend who taps their card for everything.')}", 36, "#FFFFFF", 600) +
    f'<div style="border-top:2px solid {LINE_D};padding-top:26px">' +
    p("Sources: HSBC Singapore (hsbc.com.sg); Mainly Miles review, Aug 2026. Info as of 30 Nov 2026. Education, not financial advice. Check HSBC's T&amp;Cs. Not sponsored.", 24, MUTED_D) + "</div>", dark=True))

# ---------- Card jargon, decoded ----------
n = 8; K = "CARD JARGON"
def ex(label, text, dark=False):
    bg = CARD if dark else "#FFFFFF"; bd = LINE_D if dark else LINE
    return (f'<div style="background:{bg};border:2px solid {bd};border-radius:28px;padding:30px 34px;display:flex;flex-direction:column;gap:10px">'
            f'<div style="font-size:24px;font-weight:700;letter-spacing:2px;color:{GREEN if not dark else GOLD}">{label}</div>'
            f'<div style="font-size:32px;line-height:1.4">{text}</div></div>')
def term(i, word, full, definition, example):
    return frame(K, i, n, p(f"TERM {i-1} OF 6", 26, GREEN, 700) + h(word, 112) + p(full, 34, MUTED, 600) +
                 p(definition, 38) + ex("EXAMPLE", example))
add("Jargon-01.dc.html", "Jargon cover",
    type_cover(K, f"Credit card jargon, {gold('decoded.')}", "6 terms every card in Singapore uses."))
add("Jargon-02.dc.html", "Jargon mpd", term(2, "mpd", "Miles per dollar",
    "How many airline miles each S$1 you spend earns.",
    "At 4 mpd, a S$50 dinner earns 200 miles. At 0.4 mpd, the same dinner earns 20."))
add("Jargon-03.dc.html", "Jargon bonus cap", term(3, "Bonus cap", "The ceiling on the bonus rate",
    "The most spend that earns the bonus rate in a month. Spend above it earns the much lower base rate.",
    "With a S$1,000 cap, the first S$1,000 earns the bonus. The next S$200 earns the base rate."))
add("Jargon-04.dc.html", "Jargon minimum spend", term(4, "Min. spend", "The floor before any bonus",
    "Some cards only pay the bonus if you spend at least a set amount that month. Miss it, and everything earns the base rate.",
    "Need S$800 for bonus cashback and spend S$790? You get the base rate on all S$790."))
add("Jargon-05.dc.html", "Jargon calendar vs statement month", term(5, "Calendar vs statement", "When caps and minimums reset",
    "A calendar month runs from the 1st to the month's last day. A statement month follows your billing cycle, like 15 Jan to 14 Feb.",
    "If your cap resets on the 1st but your bill runs from the 15th, track spend by calendar month, or you'll overshoot."))
add("Jargon-06.dc.html", "Jargon MCC", term(6, "MCC", "Merchant category code",
    "A 4-digit code that tells your bank what kind of shop you paid. Banks use it, not the shop's name, to decide if a spend earns the bonus.",
    "A café inside a supermarket may be coded as a supermarket, which many cards exclude from bonuses."))
add("Jargon-07.dc.html", "Jargon fees", term(7, "Fees", "The ones that quietly eat rewards",
    "<b>FX fee:</b> a percentage added to foreign-currency spend. <b>Conversion fee:</b> what some banks charge to move points to an airline. <b>Annual fee:</b> sometimes waived if you ask the bank.",
    "A 3% FX fee on S$1,000 of overseas spend adds S$30 to your bill."))
add("Jargon-08.dc.html", "Jargon wrap-up", frame(K, 8, n,
    p("SAVE THIS", 26, GOLD, 700) +
    h(f"Every Card Files post uses these 6 terms. {gold('Now you can read them all.')}", 68) +
    p("mpd · bonus cap · min. spend · calendar vs statement · MCC · fees", 32, MUTED_D, 600) +
    p(f"Send this to {gold('the friend who just got their first card.')}", 36, "#FFFFFF", 600) +
    f'<div style="border-top:2px solid {LINE_D};padding-top:26px">' +
    p("Examples are illustrative, not any specific card's terms. Education, not financial advice. Not sponsored.", 24, MUTED_D) + "</div>", dark=True))

# ---------- shared Card Files helpers ----------
def cover_slide(K, n, name, line, pills):
    return frame(K, 1, n,
        '<div style="display:flex;justify-content:center">' + card_illustration(name) + "</div>" + h(name, 84) +
        p(line, 38, "#FFFFFF", 600) +
        '<div style="display:flex;gap:16px;align-items:center">' + "".join(pill(t, i == 0) for i, t in enumerate(pills)) +
        f'<div style="{HD};font-weight:700;font-size:30px;color:{GOLD};margin-left:auto">Swipe &#8594;</div></div>', dark=True)
def glance(K, n, tiles, best):
    return frame(K, 2, n, h("At a glance") +
        '<div style="display:grid;grid-template-columns:repeat(2, minmax(0, 1fr));gap:24px">' +
        "".join(tile(a, b, c, i == 0) for i, (a, b, c) in enumerate(tiles)) + "</div>" +
        p(f"<b>Best for:</b> {best}", 32, MUTED))
def note(t):
    return (f'<div style="background:#FFFFFF;border:2px solid {LINE};border-radius:24px;padding:28px 32px;font-size:28px;line-height:1.4;color:{MUTED}">{t}</div>')
def fee_slide(K, i, n, big, sub, costs):
    return frame(K, i, n, h("Annual fee") +
        f'<div style="{HD};font-weight:700;font-size:150px;line-height:1;color:{GOLD}">{big}</div>' +
        p(sub, 36, "#FFFFFF", 500) +
        f'<div style="border:2px solid {LINE_D};border-radius:24px;padding:28px 32px;display:flex;flex-direction:column;gap:12px">'
        f'<div style="font-size:24px;font-weight:700;letter-spacing:2px;color:{GOLD}">COSTS TO KNOW</div>' +
        "".join(f'<div style="font-size:30px;line-height:1.4">{c}</div>' for c in costs) + '</div>', dark=True)
def fit_slide(K, i, n, good, skip):
    return frame(K, i, n, h("Good fit, or skip?") + '<div style="display:flex;gap:24px;align-items:stretch">' +
        col("Good fit if", good, True) + col("Skip if", skip, False) + "</div>")
def verdict(K, i, n, line, send, sources):
    return frame(K, i, n, p("THE VERDICT", 26, GOLD, 700) + h(line, 60) +
        p(f"Send this to {gold(send)}", 36, "#FFFFFF", 600) +
        f'<div style="border-top:2px solid {LINE_D};padding-top:26px">' + p(sources, 24, MUTED_D) + "</div>", dark=True)

# ---------- The Card Files #2: Citi Rewards ----------
n = 8; K = "THE CARD FILES #2"; C = "Citi-Rewards"
add(f"{C}-01.dc.html", "Citi Rewards cover", cover_slide(K, n, "Citi Rewards", f"4 mpd on online shopping. {gold('First year free.')}", ["MILES", "YR 1 FREE"]))
add(f"{C}-02.dc.html", "Citi Rewards at a glance", glance(K, n, [
    ("ANNUAL FEE", "S$196.20", "Waived in year 1"), ("MIN INCOME", "S$30,000", "S$42,000 for foreigners"),
    ("BONUS RATE", "4 mpd", "Online and shopping, capped monthly"), ("NETWORK", "Mastercard", "The Visa version ended Oct 2026")],
    "online shopping, food delivery and ride-hailing, up to S$1,000 a statement month."))
add(f"{C}-03.dc.html", "Citi Rewards how you earn", frame(K, 3, n, h("How you earn") + rows([
    ("Online purchases", "Shopping sites, online groceries, food delivery, ride-hailing"),
    ("Clothes, shoes and bags", "At department and apparel stores, online or in-store"),
    ("Everything else", "Including travel bookings and in-app mobile wallet payments")], badge=["4 mpd", "4 mpd", "0.4 mpd"]) +
    note(f'Miles shown for KrisFlyer and other partners at 2.5 points : 1 mile. <b style="color:{INK}">Same 4 mpd whether you collect KrisFlyer or Asia Miles.</b>')))
add(f"{C}-04.dc.html", "Citi Rewards fine print", frame(K, 4, n, h("The fine print") + rows([
    ("Bonus cap: S$1,000 a statement month", "9,000 bonus points. Not a calendar month, unlike some cards"),
    ("No minimum spend", None),
    ("No bonus on travel", "Airlines, hotels, travel agencies and booking sites earn 0.4 mpd"),
    ("No bonus on in-app wallet payments", "Paying with a mobile wallet inside an app earns 0.4 mpd"),
    ("Some spend earns nothing", "Including insurance, utilities, government, education and transit")])))
add(f"{C}-05.dc.html", "Citi Rewards annual fee", fee_slide(K, 5, n, "S$196.20",
    "Waived in year 1. After that, a waiver is on request and at Citi's discretion.",
    ["27.9% effective interest if you don't pay in full", "3.25% fee on foreign currency spend"]))
add(f"{C}-06.dc.html", "Citi Rewards redeeming", frame(K, 6, n, h("Redeeming") +
    f'<div style="background:#FFFFFF;border:2px solid {LINE};border-radius:24px;overflow:hidden">'
    f'<div style="display:grid;grid-template-columns:repeat(3, minmax(0, 1fr));font-size:24px;font-weight:700;letter-spacing:2px;color:{MUTED}">'
    f'<div style="padding:20px 24px">PARTNER</div><div style="padding:20px 24px">POINTS : MILES</div><div style="padding:20px 24px">EARN RATE</div></div>'
    + rr("KrisFlyer, Asia Miles, BA Avios and more", "2.5 : 1", "4 mpd", True) + "</div>" +
    rows([("S$27.25 fee per transfer", None), ("Minimum transfer: 25,000 points", "That's 10,000 miles"),
          ("Points last 5 years", "In fixed 5-year periods from card approval"), ("Points don't pool across Citi cards", None)])))
add(f"{C}-07.dc.html", "Citi Rewards good fit or skip", fit_slide(K, 7, n,
    ["You shop, order food or book rides online a lot", "You collect KrisFlyer and want a full 4 mpd", "You're in the S$30,000 income tier"],
    ["Most of your spend is in-store dining or travel", "You pay mostly with mobile wallets inside apps", "You don't want to deal with a fee from year 2"]))
add(f"{C}-08.dc.html", "Citi Rewards verdict", verdict(K, 8, n,
    "A 4 mpd card for online spend that pays the same rate to KrisFlyer, up to S$1,000 a statement month. Plan for the fee from year 2.",
    "the friend who orders delivery every night.",
    "Sources: Citibank Singapore (citibank.com.sg); Mainly Miles review, Aug 2026. Info as of 1 Dec 2026. Education, not financial advice. Check Citi's T&amp;Cs. Not sponsored."))

# ---------- The Card Files #3: UOB Absolute Cashback ----------
n = 8; K = "THE CARD FILES #3"; C = "UOB-Absolute"
add(f"{C}-01.dc.html", "UOB Absolute cover", cover_slide(K, n, "UOB Absolute Cashback", f"1.7% cashback. {gold('No cap, no minimum spend.')}", ["CASHBACK", "YR 1 FREE"]))
add(f"{C}-02.dc.html", "UOB Absolute at a glance", glance(K, n, [
    ("CASHBACK", "1.7%", "No cap, no minimum spend"), ("MIN INCOME", "S$30,000", "S$40,000 for foreigners"),
    ("ANNUAL FEE", "S$196.20", "Waived in year 1"), ("NETWORK", "Amex", "Not every shop accepts it")],
    "people who want one simple card and don't want to track categories, caps or minimums."))
add(f"{C}-03.dc.html", "UOB Absolute how you earn", frame(K, 3, n, h("How you earn") + rows([
    ("Local spend", "Including SimplyGo bus and train rides"),
    ("Overseas spend", "In any currency, before FX fees"),
    ("Selected categories", "Education, government and tax, healthcare, utilities, rent, charity, Grab top-ups")], badge=["1.7%", "1.7%", "0.3%"]) +
    note(f'Since 4 Sep 2026, the 0.3% categories also apply to overseas spend. <b style="color:{INK}">NETS payments earn nothing.</b>')))
add(f"{C}-04.dc.html", "UOB Absolute fine print", frame(K, 4, n, h("The fine print") + rows([
    ("No cap, no minimum spend", "Every eligible dollar earns, from the first one"),
    ("Counted per statement month", "Credited in the next statement, then offsets your bill"),
    ("It's a bill credit, not cash", "You can't withdraw it, and it can't pay fees or interest"),
    ("Earns nothing on", "NETS, instalment plans, cash advances, balance transfers"),
    ("It's an Amex", "Some merchants don't take it, so keep a backup card")])))
add(f"{C}-05.dc.html", "UOB Absolute annual fee", fee_slide(K, 5, n, "S$196.20",
    "Waived in year 1. From year 2, you need about S$960 a month of 1.7% spend just to earn the fee back.",
    ["27.8% p.a. interest if you don't pay in full", "3.25% fee on foreign currency spend"]))
add(f"{C}-06.dc.html", "UOB Absolute the maths", frame(K, 6, n, h("The maths") +
    '<div style="display:grid;grid-template-columns:repeat(2, minmax(0, 1fr));gap:24px">' +
    tile("S$500 A MONTH", "S$102", "Cashback a year") + tile("S$1,000 A MONTH", "S$204", "Cashback a year") +
    tile("S$1,500 A MONTH", "S$306", "Cashback a year", True) + tile("S$2,000 A MONTH", "S$408", "Cashback a year") + "</div>" +
    p("Illustrative: all spend at 1.7%, before the annual fee. Spend in the 0.3% categories earns less.", 28, MUTED)))
add(f"{C}-07.dc.html", "UOB Absolute good fit or skip", fit_slide(K, 7, n,
    ["You want one card and zero tracking", "Your spend is spread across many categories", "You have big bills, like insurance, that other cards exclude"],
    ["You can fit most spend into 4 mpd or higher-cashback categories", "You pay mostly by NETS or where Amex isn't taken", "You spend well under S$960 a month after year 1"]))
add(f"{C}-08.dc.html", "UOB Absolute verdict", verdict(K, 8, n,
    "One of the simplest cashback cards around: 1.7% on almost everything, no cap and no minimum. The catch is the fee from year 2.",
    "the friend who hates tracking spend.",
    "Sources: UOB Singapore card T&amp;Cs (v3.0, 4 Aug 2026) and uob.com.sg; SingSaver. Info as of 1 Dec 2026. Education, not financial advice. Check UOB's T&amp;Cs. Not sponsored."))

# ---------- Miles vs cashback ----------
n = 7; K = "CARD STRATEGY"; C = "Miles-vs-Cashback"
add(f"{C}-01.dc.html", "Miles vs cashback cover", type_cover(K, f"Miles vs cashback: {gold('the maths at S$1,500 a month.')}", "Same spend, two cards. Which comes out ahead?"))
add(f"{C}-02.dc.html", "Miles vs cashback setup", frame(K, 2, n, h("The setup") + rows([
    ("S$1,500 of eligible spend a month", "S$18,000 a year"),
    ("Card A: flat cashback", "1.7% on everything, no cap"),
    ("Card B: a 4 mpd miles card", "4 mpd on the first S$1,000 a month, 0.4 mpd on the rest")]) +
    note("Both are illustrative cards. Real cards have their own categories, caps and fees.")))
add(f"{C}-03.dc.html", "Miles vs cashback card A", frame(K, 3, n, p("CARD A: CASHBACK", 26, GREEN, 700) +
    h(f"S$306 a year", 120) + p("S$18,000 x 1.7% = S$306, paid as a bill credit. No redemption, no expiry worries.", 38)))
add(f"{C}-04.dc.html", "Miles vs cashback card B", frame(K, 4, n, p("CARD B: MILES", 26, GREEN, 700) +
    h("50,400 miles a year", 104) + rows([("S$1,000 x 4 mpd", "4,000 miles a month"), ("S$500 x 0.4 mpd", "200 miles a month"),
    ("4,200 x 12 months", "50,400 miles a year")])))
add(f"{C}-05.dc.html", "Miles vs cashback what miles are worth", frame(K, 5, n, h("What are 50,400 miles worth?") +
    '<div style="display:grid;grid-template-columns:repeat(3, minmax(0, 1fr));gap:20px">' +
    tile("AT 1¢ A MILE", "S$504", "") + tile("AT 1.5¢", "S$756", "", True) + tile("AT 2¢", "S$1,008", "") + "</div>" +
    p("A mile has no fixed value. It depends on what you redeem: premium-cabin flights usually get more per mile than economy or vouchers.", 32, MUTED) +
    p(f"Break-even here: miles beat S$306 cashback if each mile is worth <b>more than about 0.61¢</b>.", 34, INK, 600)))
add(f"{C}-06.dc.html", "Miles vs cashback the catch", frame(K, 6, n, h("The catch") + rows([
    ("Miles only pay when you redeem them", "Award seats can be hard to get, and points expire"),
    ("Transfers can cost money", "Many banks charge about S$25–27 per conversion"),
    ("Your spend has to fit the bonus", "Spend outside the categories or above the cap earns far less"),
    ("Cashback is certain", "It lands on your bill every month, with nothing to manage")])))
add(f"{C}-07.dc.html", "Miles vs cashback wrap", frame(K, 7, n, p("SO WHICH ONE?", 26, GOLD, 700) +
    h(f"Miles can be worth more. {gold('Cashback is worth something for sure.')}", 66) +
    p("If you'll travel and redeem well, miles often come out ahead. If you won't, take the cash.", 34, "#FFFFFF", 500) +
    p(f"Team miles or team cashback? {gold('Comment below.')}", 36, "#FFFFFF", 600) +
    f'<div style="border-top:2px solid {LINE_D};padding-top:26px">' +
    p("All figures are illustrative maths, not any specific card. Mile values are assumptions. Education, not financial advice. Not sponsored.", 24, MUTED_D) + "</div>", dark=True))

# ---------- Emergency fund ----------
n = 7; K = "BEYOND CARDS"; C = "Emergency-Fund"
add(f"{C}-01.dc.html", "Emergency fund cover", type_cover(K, f"Emergency fund: {gold('how much is enough?')}", "The first money goal before anything else."))
add(f"{C}-02.dc.html", "Emergency fund what it is", frame(K, 2, n, h("What it's for") + rows([
    ("Losing your job", "Rent and bills keep coming while you look"),
    ("Medical bills", "The part insurance doesn't cover"),
    ("Urgent repairs", "Phone, laptop, home, the stuff you can't wait on")]) +
    note(f'<b style="color:{INK}">Not for:</b> holidays, sales or a new phone you just want. That\'s a separate savings goal.')))
add(f"{C}-03.dc.html", "Emergency fund guideline", frame(K, 3, n, p("A COMMON RULE OF THUMB", 26, GREEN, 700) +
    h(f"3 to 6 months of essential expenses", 96) +
    p("Closer to 6 if your income is less stable or others depend on you. Closer to 3 if your job is very secure.", 36, MUTED)))
add(f"{C}-04.dc.html", "Emergency fund maths", frame(K, 4, n, h("Do the maths") + rows([
    ("Housing", "Rent, or your share at home"), ("Food and groceries", None), ("Transport", None), ("Phone, insurance, bills", None)]) +
    '<div style="display:grid;grid-template-columns:repeat(2, minmax(0, 1fr));gap:24px">' +
    tile("3 MONTHS", "S$5,400", "At S$1,800 a month", True) + tile("6 MONTHS", "S$10,800", "At S$1,800 a month") + "</div>" +
    p("Illustrative: S$1,800 a month of essentials. Use your own numbers.", 26, MUTED)))
add(f"{C}-05.dc.html", "Emergency fund where", frame(K, 5, n, h("Where to keep it") + rows([
    ("Safe", "Its value shouldn't swing with markets"),
    ("Quick to reach", "You can get it within a day or two"),
    ("Separate from spending money", "So it doesn't quietly get used")]) +
    note("Many people use a separate savings account for this. Compare interest rates and withdrawal rules before you pick one.")))
add(f"{C}-06.dc.html", "Emergency fund build", frame(K, 6, n, h("How to build it") + rows([
    ("Start with 1 month", "A smaller first target is easier to hit"),
    ("Automate it on payday", "A fixed transfer before you spend"),
    ("Refill after you use it", "Then go back to your other goals")])))
add(f"{C}-07.dc.html", "Emergency fund wrap", frame(K, 7, n, p("SAVE THIS", 26, GOLD, 700) +
    h(f"Build the fund first. {gold('Then optimise the cards.')}", 72) +
    p(f"How many months do you have saved? {gold('Comment below.')}", 36, "#FFFFFF", 600) +
    f'<div style="border-top:2px solid {LINE_D};padding-top:26px">' +
    p("Education, not financial advice. Figures are illustrative. Not sponsored.", 24, MUTED_D) + "</div>", dark=True))

# ---------- My money setup ----------
n = 7; K = "MY JOURNEY"; C = "Money-Setup"
add(f"{C}-01.dc.html", "Money setup cover", type_cover(K, f"My card setup in my late 20s: {gold('just 2 cards.')}", "Simple on purpose. Here's how it works."))
add(f"{C}-02.dc.html", "Money setup the idea", frame(K, 2, n, h("The idea") + rows([
    ("Two cards, two clear jobs", "No juggling five cards and ten caps"),
    ("Card 1: shopping and entertainment", "DBS Chromo"),
    ("Card 2: dining, commute and groceries", "OCBC 365")]) +
    note("This is my setup for my spending, not a recommendation for yours.")))
add(f"{C}-03.dc.html", "Money setup Chromo", frame(K, 3, n, p("CARD 1: DBS CHROMO", 26, GREEN, 700) +
    h(f"Up to 5% on its top 2 categories", 84) + rows([
    ("Ranks 6 categories every calendar month", "Dining, travel, shopping, transport, entertainment, wellness"),
    ("Your top 2 earn 5%", "1% base + 4% bonus, with S$500 of eligible spend that month"),
    ("Why it works for me", "Only shopping and entertainment go on it, so they're its top 2")])))
add(f"{C}-04.dc.html", "Money setup OCBC 365", frame(K, 4, n, p("CARD 2: OCBC 365", 26, GREEN, 700) +
    h(f"6% on dining, commute and groceries", 84) + rows([
    ("Dining", "Restaurants, cafes, fast food, food delivery"),
    ("Land transport", "SimplyGo bus and train rides, ride-hailing, taxis"),
    ("Groceries", "Supermarkets, in-store and online")]) +
    note(f'Needs S$800 of spend in a calendar month. <b style="color:{INK}">Capped at S$160 cashback a month.</b>')))
add(f"{C}-05.dc.html", "Money setup the catches", frame(K, 5, n, h("The catches") + rows([
    ("Two minimums to hit", "S$500 on Chromo + S$800 on OCBC 365 = S$1,300 a month"),
    ("Miss one, and that card drops to base", "1% on Chromo, 0.25% on OCBC 365"),
    ("Chromo's bonus is capped", "S$30 per category a month (reached at S$750), S$150 total"),
    ("Chromo earns nothing overseas", "No FX fee, but no cashback either"),
    ("Chromo is only for ages 21–29 when you apply", None)])))
add(f"{C}-06.dc.html", "Money setup fees", frame(K, 6, n, h("Fees") +
    '<div style="display:grid;grid-template-columns:repeat(2, minmax(0, 1fr));gap:24px">' +
    tile("DBS CHROMO", "S$196.20", "Waived for the first 5 years", True) +
    tile("OCBC 365", "S$196.20", "Waived for 2 years, then with S$10,000 a year of spend") + "</div>" +
    p("So year 1 costs me nothing in fees, as long as I pay in full every month.", 32, MUTED)))
add(f"{C}-07.dc.html", "Money setup wrap", frame(K, 7, n, p("YOUR TURN", 26, GOLD, 700) +
    h(f"Start simple. {gold('Add cards only when your spending needs them.')}", 66) +
    p(f"What's your setup? {gold('Comment below.')}", 36, "#FFFFFF", 600) +
    f'<div style="border-top:2px solid {LINE_D};padding-top:26px">' +
    p("My setup, not a recommendation. Info as of 1 Dec 2026 from DBS, OCBC and SingSaver. Check each bank's T&amp;Cs. Education, not financial advice. Not sponsored.", 24, MUTED_D) + "</div>", dark=True))

# ---------- 5 card mistakes ----------
n = 7; K = "CARD BASICS"; C = "Card-Mistakes"
def mistake(i, num, title, why, ex_label, ex_text):
    return frame(K, i, n, p(f"MISTAKE {num} OF 5", 26, GREEN, 700) + h(title, 88) + p(why, 36) + ex(ex_label, ex_text))
add(f"{C}-01.dc.html", "Card mistakes cover", type_cover(K, f"5 credit card mistakes that {gold('cost more than any cashback.')}", "Rewards only work if you avoid these first."))
add(f"{C}-02.dc.html", "Mistake 1", mistake(2, 1, "Paying only the minimum",
    "Whatever you don't pay off gets charged interest, typically around 27.8% a year at Singapore banks.",
    "THE MATHS", "S$1,000 left unpaid at 27.8% a year is about S$23 of interest a month. That is more than 1.7% cashback earns on S$1,300 of spend."))
add(f"{C}-03.dc.html", "Mistake 2", mistake(3, 2, "Missing the due date",
    "Pay late and you can get a late fee and interest, and you may lose your interest-free period.",
    "TYPICAL COST", "Late fees are around S$100 at several big banks. One late payment can cancel out months of cashback."))
add(f"{C}-04.dc.html", "Mistake 3", mistake(4, 3, "Paying in SGD overseas",
    "When a shop abroad offers to charge you in SGD, it uses its own exchange rate, which is usually worse.",
    "THE FIX", "Always choose the local currency. Your card's own FX fee (often 3.25%) still applies, but you skip the shop's markup."))
add(f"{C}-05.dc.html", "Mistake 4", mistake(5, 4, "Spending more to chase a bonus",
    "A minimum spend is only worth hitting with money you were going to spend anyway.",
    "THE MATHS", "Spending an extra S$200 to unlock S$20 of cashback still leaves you S$180 poorer."))
add(f"{C}-06.dc.html", "Mistake 5", mistake(6, 5, "Taking a cash advance",
    "Withdrawing cash on a credit card usually means an upfront fee plus interest from day one. There's no interest-free period.",
    "THE FIX", "Treat it as a last resort. An emergency fund is the cheaper backup."))
add(f"{C}-07.dc.html", "Card mistakes wrap", frame(K, 7, n, p("SAVE THIS", 26, GOLD, 700) +
    h(f"Pay in full, on time. {gold('Then chase the rewards.')}", 70) +
    p(f"Which mistake have you made? {gold('No judgement, comment below.')}", 36, "#FFFFFF", 600) +
    f'<div style="border-top:2px solid {LINE_D};padding-top:26px">' +
    p("Rates and fees vary by bank and card, so check your card's T&amp;Cs. Info as of 1 Dec 2026. Figures are illustrative. Education, not financial advice. Not sponsored.", 24, MUTED_D) + "</div>", dark=True))

# ---------- canvas.json ----------
groups = [("Intro", "Launch post: Intro"), ("HSBC-Revolution", "The Card Files #1: HSBC Revolution"), ("Jargon", "Sat 5 Dec: Credit card jargon, decoded"), ("Citi-Rewards", "Wed 9 Dec: The Card Files #2, Citi Rewards"), ("UOB-Absolute", "Sat 12 Dec: The Card Files #3, UOB Absolute Cashback"), ("Miles-vs-Cashback", "Mon 14 Dec: Miles vs cashback"), ("Emergency-Fund", "Fri 18 Dec: Emergency fund"), ("Money-Setup", "Sun 20 Dec: My money setup"), ("Card-Mistakes", "Thu 3 Dec: 5 credit card mistakes")]
boards, order, notes = {}, [], {}
y = 300
for gi, (prefix, label) in enumerate(groups):
    files = sorted(k for k in slides if k.startswith(prefix))
    x = 0
    for f in files:
        t, _, w, hh = slides[f]
        boards[f] = {"x": x, "y": y, "w": w, "h": hh, "title": t}
        order.append(f); x += w + 80
    notes[f"row{gi}"] = {"x": 0, "y": y - 260, "text": label, "kind": "title1", "maxW": x - 80}
    y += 1350 + 120 + 300
canvas = {"v": 3, "createdOnFiles": {"v": 1, "at": datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")},
          "title": "Cards & Cents — Launch posts", "launch": {"view": "canvas"}, "pages": [],
          "boards": boards, "order": order, "notes": notes, "designSystems": []}
json.dump(canvas, open(os.path.join(PROJ, "canvas.json"), "w"), indent=1, ensure_ascii=False)
for f, (t, html, w, hh) in slides.items():
    open(os.path.join(PROJ, f), "w").write(html)
print(json.dumps([{"as": "project/" + f, "path": os.path.join(PROJ, f)} for f in order]))
