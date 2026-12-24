"""Reels for 27, 28, 30, 31 Dec 2026. Usage: python3 week53.py <deposit|fare|often|newyear> <out> [stills]"""
import math, random, subprocess, sys
from PIL import Image, ImageDraw
from citi_game import W, H, FPS, INK, CARD, LINE, GOLD, GREEN, RED, MUTED, WHITE, BLACK, BOLD, SEMI, REG, ease, back, center_text, wrap, mix
from week52 import bg, pop, fade, para, timer, disclaimer, audio

def P(t, t0, base, t00=False): return BLACK(int(base * (pop(t, t0) if t > .02 or not t00 else .95)))
def box(d, xy, k=1, out=LINE, fill=CARD, w=5, r=40): d.rounded_rectangle(xy, radius=r, fill=mix(INK, fill, k), outline=mix(INK, out, k), width=w)
def mid(d, cx, y, s, f, c): d.text((cx - d.textlength(s, font=f) / 2, y), s, font=f, fill=c)

# ------------------------------------------------ 28 Dec: 7:44 or 7:46
def clock(d, cx, cy, r, m, col):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(240, 244, 240), outline=col, width=14)
    for i in range(12):
        a = i * math.pi / 6; d.line([(cx + r*.76*math.sin(a), cy - r*.76*math.cos(a)), (cx + r*.86*math.sin(a), cy - r*.86*math.cos(a))], fill=(90, 110, 102), width=6)
    a = (7 + m / 60) * math.pi / 6; d.line([(cx, cy), (cx + r*.46*math.sin(a), cy - r*.46*math.cos(a))], fill=INK, width=14)
    a = m * math.pi / 30; d.line([(cx, cy), (cx + r*.7*math.sin(a), cy - r*.7*math.cos(a))], fill=RED, width=9)
    d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=INK)
def train(d, x, y):
    d.line([(0, y + 172), (W, y + 172)], fill=LINE, width=8)
    for c in range(3):
        x0 = x + c * 370
        d.rounded_rectangle([x0, y, x0 + 356, y + 150], radius=26, fill=(225, 232, 228)); d.rectangle([x0, y + 100, x0 + 356, y + 122], fill=GREEN)
        for w in range(3): d.rounded_rectangle([x0 + 26 + w*108, y + 26, x0 + 114 + w*108, y + 84], radius=10, fill=(40, 70, 60))
        for w in (70, 286): d.ellipse([x0 + w - 20, y + 138, x0 + w + 20, y + 178], fill=(60, 80, 72))
def fare(t):
    img, d = bg(t, "")
    if t < 2.4:
        center_text(d, 290, "Same MRT ride.", P(t, 0, 104, True), WHITE)
        center_text(d, 415, "One tap is 50 cents cheaper.", BOLD(52), GOLD)
        for cx, m, s in ((310, 44, "7:44am"), (770, 46, "7:46am")):
            clock(d, cx, 760, 180, m, GOLD); mid(d, cx, 970, s, BLACK(72), WHITE)
        center_text(d, 1120, "Which one?", BLACK(76), WHITE); train(d, -1200 + t * 620, 1280)
        return img
    if t < 6.0:
        center_text(d, 290, "Fares went up on 26 Dec", BLACK(66), WHITE)
        center_text(d, 430, "+13 cents", P(t, 2.4, 170), RED)
        fade(d, t, 2.7, 640, "per adult card trip over 3.2km", SEMI(46), WHITE)
        k = ease((t - 3.6) / .4)
        if k > 0:
            box(d, [90, 790, 990, 1110], k, GOLD)
            center_text(d, 825, "Jurong East to Bishan", BOLD(44), mix(CARD, MUTED, k))
            mid(d, 275, 930, "S$2.15", BLACK(84), mix(CARD, MUTED, k))
            if t > 4.2: mid(d, 785, 922, "S$2.28", P(t, 4.2, 94), RED)
            d.line([(455, 978), (530, 978)], fill=mix(CARD, WHITE, k), width=10); d.polygon([(525, 952), (565, 978), (525, 1004)], fill=mix(CARD, WHITE, k))
        return img
    if t < 10.4:
        center_text(d, 290, "Tap in before 7:45am", P(t, 6.0, 80), GREEN)
        center_text(d, 395, "on a weekday, and the train is cheaper", SEMI(44), WHITE)
        for cx, m, s, pr, col, t0 in ((310, 44, "7:44am", "S$1.78", GREEN, 6.8), (770, 46, "7:46am", "S$2.28", RED, 6.4)):
            on = t > t0; box(d, [cx - 215, 500, cx + 215, 1110], 1, col if on else LINE)
            clock(d, cx, 680, 135, m, col if on else MUTED); mid(d, cx, 840, s, BLACK(58), WHITE)
            if on: mid(d, cx, 945, pr, P(t, t0, 104), col)
        if t > 8.0: center_text(d, 1160, "That's below the old fare too.", P(t, 8.0, 60), GOLD)
        train(d, -1200 + (t - 6) * 560, 1300)
        return img
    if t < 14.6:
        n = int(20 * ease((t - 10.8) / 1.5)) if t > 10.8 else 0
        center_text(d, 290, "20 early mornings a month", BLACK(66), WHITE)
        center_text(d, 420, f"S${n*.5:.2f}", BLACK(190), GREEN); fade(d, t, 10.6, 650, "saved", SEMI(50), WHITE)
        k = ease((t - 12.2) / .4)
        if k > 0:
            box(d, [90, 780, 990, 980], k, RED); center_text(d, 812, "The fare rise costs", SEMI(42), mix(CARD, WHITE, k)); center_text(d, 875, "about S$5.20 for 40 trips", BLACK(58), mix(CARD, WHITE, k))
        if t > 13.0: para(d, t, 13.0, 1040, "MRT and LRT only. Weekdays, not public holidays. Up to 50 cents off.", SEMI(42), MUTED)
        return img
    center_text(d, 320, "Wake up early:", P(t, 14.6, 92), WHITE); center_text(d, 430, "can or cannot?", P(t, 14.7, 100), GOLD)
    fade(d, t, 15.0, 590, "Comment CAN or CANNOT", BLACK(58), WHITE)
    fade(d, t, 15.3, 690, "Send this to your MRT kaki", SEMI(46), WHITE)
    disclaimer(d, t, 15.6, 830, "Adult card fares from the Public Transport Council, from 26 Dec 2026. Example trip 16.6km. Savings are illustrative. Info as of 24 Dec 2026. Education, not financial advice. Not sponsored.")
    train(d, -1250 + (t - 14.6) * 520, 1240)
    return img
FARE_EV = [("whoosh", 2.4), ("thud", 2.5), ("pop", 4.2), ("chime", 6.0), ("pop", 6.4), ("ding", 6.8), ("whoosh", 10.4)] + [("tick", 10.8 + i*.12) for i in range(10)] + [("thud", 12.2), ("whoosh", 14.6)]

# ------------------------------------------------ 30 Dec: which costs more in a year
def ic(d, kind, cx, cy):
    c = (240, 236, 224)
    if kind == "tea":
        d.line([(cx + 10, cy - 60), (cx + 45, cy - 140)], fill=RED, width=16)
        d.polygon([(cx - 75, cy - 70), (cx + 75, cy - 70), (cx + 52, cy + 110), (cx - 52, cy + 110)], fill=(214, 168, 120)); d.rounded_rectangle([cx - 86, cy - 88, cx + 86, cy - 62], radius=10, fill=c)
        for x, y in ((-32, 88), (0, 92), (32, 88), (-18, 62), (18, 62)): d.ellipse([cx + x - 14, cy + y - 14, cx + x + 14, cy + y + 14], fill=(50, 32, 26))
    elif kind == "tv":
        d.rounded_rectangle([cx - 120, cy - 90, cx + 120, cy + 65], radius=18, fill=c); d.rounded_rectangle([cx - 104, cy - 74, cx + 104, cy + 49], radius=10, fill=(40, 70, 60))
        d.polygon([(cx - 26, cy - 48), (cx - 26, cy + 24), (cx + 40, cy - 12)], fill=GOLD); d.rectangle([cx - 50, cy + 85, cx + 50, cy + 100], fill=c); d.rectangle([cx - 10, cy + 60, cx + 10, cy + 90], fill=c)
    elif kind == "gym":
        d.rectangle([cx - 110, cy - 11, cx + 110, cy + 11], fill=c)
        for s in (-1, 1):
            for o, h in ((62, 78), (96, 54)): d.rounded_rectangle([cx + s*o - 15, cy - h, cx + s*o + 15, cy + h], radius=10, fill=GOLD)
    elif kind == "car":
        d.polygon([(cx - 70, cy - 10), (cx - 42, cy - 70), (cx + 42, cy - 70), (cx + 76, cy - 10)], fill=c); d.polygon([(cx - 48, cy - 12), (cx - 30, cy - 55), (cx + 32, cy - 55), (cx + 52, cy - 12)], fill=(40, 70, 60))
        d.rounded_rectangle([cx - 125, cy - 14, cx + 125, cy + 52], radius=22, fill=GREEN)
        for x in (-68, 68): d.ellipse([cx + x - 32, cy + 22, cx + x + 32, cy + 86], fill=(25, 35, 31)); d.ellipse([cx + x - 14, cy + 40, cx + x + 14, cy + 68], fill=c)
    elif kind == "kopi":
        for x in (-30, 0, 30): d.arc([cx + x - 12, cy - 130, cx + x + 12, cy - 80], 90, 270, fill=MUTED, width=6)
        d.arc([cx + 45, cy - 40, cx + 115, cy + 35], -90, 90, fill=c, width=16); d.rounded_rectangle([cx - 80, cy - 65, cx + 75, cy + 70], radius=30, fill=c)
        d.ellipse([cx - 68, cy - 78, cx + 63, cy - 42], fill=(92, 56, 36)); d.ellipse([cx - 115, cy + 66, cx + 110, cy + 98], fill=c)
    elif kind == "bag":
        d.arc([cx - 45, cy - 130, cx + 45, cy - 50], 180, 360, fill=c, width=14); d.line([(cx - 38, cy - 92), (cx - 38, cy - 70)], fill=c, width=14); d.line([(cx + 38, cy - 92), (cx + 38, cy - 70)], fill=c, width=14)
        d.rounded_rectangle([cx - 95, cy - 72, cx + 95, cy + 90], radius=22, fill=(226, 140, 70))
        for x in (-48, 48): d.rectangle([cx + x - 7, cy - 72, cx + x + 7, cy + 90], fill=(180, 100, 44))
RD = [(("tea", "Bubble tea", "S$6, twice a week", 624), ("tv", "Streaming", "S$20 a month", 240)),
      (("gym", "Gym", "S$75 a month", 900), ("car", "Ride home", "S$18, once a week", 936)),
      (("bag", "Weekend trip", "S$700, once a year", 700), ("kopi", "Daily kopi", "S$2 a day", 730))]
OI, OR = 1.8, 4.3; OC = OI + 3 * OR
def often(t):
    img, d = bg(t, "")
    if t < OI:
        center_text(d, 290, "Which costs more", P(t, 0, 100, True), WHITE); center_text(d, 405, "in a year?", P(t, 0, 100, True), GOLD)
        for cx, kind, s1, s2 in ((310, "bag", "Weekend trip", "S$700, once"), (770, "kopi", "Daily kopi", "S$2 a day")):
            box(d, [cx - 215, 580, cx + 215, 1060]); ic(d, kind, cx, 770 + 8*math.sin(t*7 + cx)); mid(d, cx, 895, s1, BLACK(54), WHITE); mid(d, cx, 970, s2, SEMI(40), GOLD)
        fade(d, t, .5, 1130, "3 rounds. Trust your gut.", BOLD(50), WHITE)
        return img
    if t < OC:
        r = int((t - OI) // OR); lt = t - OI - r * OR; A = RD[r]; win = 0 if A[0][3] > A[1][3] else 1; rev = lt > 2.3
        d.text((90, 290), f"Round {r + 1} of 3", font=BOLD(40), fill=GOLD); d.text((90, 345), "Costs more in a year?", font=BLACK(70), fill=WHITE)
        for i, (kind, n1, n2, tot) in enumerate(A):
            cx = 310 + 460 * i + (1 - ease(lt / .35)) * (-700 if i == 0 else 700); w = rev and i == win
            box(d, [cx - 215, 480, cx + 215, 1120], 1, GREEN if w else (LINE if rev else mix(LINE, GOLD, .5 + .5*math.sin(lt*8))), (28, 78, 58) if w else CARD, 8)
            ic(d, kind, cx, 670); mid(d, cx, 805, n1, BLACK(52), WHITE); mid(d, cx, 878, n2, SEMI(38), GOLD)
            if rev: v = int(tot * ease((lt - 2.3) / .6)); mid(d, cx, 975, f"S${v}", BLACK(int(100 if w else 76)), GREEN if w else MUTED)
        if not rev:
            if lt > .35: timer(d, min(2.99, (lt - .35) * 1.55), 1180)
        else:
            s = [("Twice a week adds up fast.",), ("S$36 apart. Closer than you'd think.",), ("Kopi wins. Small but daily.",)][r][0]
            fade(d, t, OI + r*OR + 2.7, 1190, s, BOLD(48), WHITE)
        return img
    center_text(d, 300, "It's not the price.", P(t, OC, 90), WHITE); center_text(d, 410, "It's how often.", P(t, OC + .15, 104), GOLD)
    para(d, t, OC + .8, 580, "Keep the ones you love. Know the number for the rest.", SEMI(46), WHITE)
    fade(d, t, OC + 1.4, 760, "Comment your score /3", BLACK(66), WHITE); fade(d, t, OC + 1.7, 860, "Send this to your bubble tea kaki", SEMI(44), GOLD)
    disclaimer(d, t, OC + 1.9, 990, "Prices are illustrative examples, not averages. Yearly totals use 52 weeks, 12 months and 365 days. Education, not financial advice. Not sponsored.")
    return img
OFT_EV = [x for r in range(3) for x in [("whoosh", OI + r*OR)] + [("tick", OI + r*OR + .35 + s*.645) for s in range(3)] + [("ding", OI + r*OR + 2.3)]] + [("chime", OC)]

# ------------------------------------------------ 31 Dec: 52-week challenge
def works(d, t, seed=1, a=1.0, ys=(1200, 1560)):
    r = random.Random(seed)
    for i in range(16):
        t0 = i * .62 - 1.2 + r.uniform(0, .3); cx, cy, R = r.uniform(120, 960), r.uniform(*ys), r.uniform(120, 190); col = r.choice([GOLD, (230, 110, 96), (110, 210, 150), (140, 190, 245)]); lt = (t - t0) % 9.6
        if lt > 1.5: continue
        k = ease(lt / .9); f = a * max(0, 1 - lt / 1.5)
        for j in range(18):
            an = j / 18 * 2 * math.pi; x, y = cx + R*k*math.cos(an), cy + R*k*math.sin(an) + 40*lt*lt; x1, y1 = cx + R*k*.78*math.cos(an), cy + R*k*.78*math.sin(an) + 40*lt*lt
            d.line([(x1, y1), (x, y)], fill=mix(INK, col, f), width=6)
def bars(d, vals, upto, y0, h, hi=None):
    for i, v in enumerate(vals):
        x = 90 + i * 17.35; on = i < upto; c = (hi if hi and i >= 48 else GREEN) if on else LINE
        d.rounded_rectangle([x, y0 - max(8, h * v / 52), x + 13, y0], radius=4, fill=c)
def newyear(t):
    img, d = bg(t, "")
    if t < 2.4:
        works(d, t + 1.0, 3)
        center_text(d, 330, "S$1 this week.", P(t, 0, 110, True), WHITE); center_text(d, 520, "S$1,378", P(t, 0, 215, True), GOLD)
        center_text(d, 770, "by next New Year.", BLACK(84), WHITE); fade(d, t, .6, 930, "Here's how.", BOLD(56), GREEN)
        return img
    if t < 8.4:
        n = max(1, min(52, int(1 + 51 * max(0, (t - 3.0) / 4.2) ** 1.5))) if t > 2.9 else 1; tot = n * (n + 1) // 2
        center_text(d, 285, "Add S$1 more each week", BLACK(68), WHITE)
        mid(d, 310, 410, f"Week {n}", BLACK(64), MUTED); mid(d, 770, 410, f"save S${n}", BLACK(64), GREEN)
        center_text(d, 520, f"S${tot:,}", BLACK(190), GOLD)
        bars(d, range(1, 53), n, 1180, 400)
        if t > 7.2: fade(d, t, 7.2, 1240, "52 weeks. S$1,378.", BLACK(60), WHITE)
        return img
    if t < 11.4:
        center_text(d, 285, "But there's a catch", P(t, 8.4, 88), RED)
        bars(d, range(1, 53), 52, 1000, 400, RED)
        fade(d, t, 8.9, 1060, "The last 4 weeks cost S$202", BLACK(60), WHITE); fade(d, t, 9.3, 1145, "in December, when gifts and parties hit", SEMI(44), MUTED)
        return img
    if t < 15.2:
        k = ease((t - 11.9) / .8)
        center_text(d, 285, "So flip it.", P(t, 11.4, 120), GREEN); center_text(d, 430, "Start with S$52, end with S$1.", BOLD(52), WHITE)
        bars(d, [(i + 1) * (1 - k) + (52 - i) * k for i in range(52)], 52, 1000, 400, GOLD)
        fade(d, t, 12.8, 1060, "Same S$1,378.", BLACK(60), WHITE); fade(d, t, 13.2, 1145, "December's 4 weeks: just S$10", BLACK(56), GOLD)
        return img
    works(d, t, 5, 1, (1470, 1640))
    center_text(d, 300, "Happy New Year!", P(t, 15.2, 108), GOLD)
    fade(d, t, 15.5, 460, "Which way would you go?", BLACK(66), WHITE)
    for cx, s1, s2, c in ((310, "1", "start small", GREEN), (770, "52", "start big", GOLD)):
        k = ease((t - 15.8) / .35)
        if k > 0: box(d, [cx - 215, 580, cx + 215, 870], k, c, w=7); mid(d, cx, 600, s1, BLACK(150), mix(CARD, c, k)); mid(d, cx, 785, s2, BOLD(44), mix(CARD, WHITE, k))
    fade(d, t, 16.2, 920, "Comment 1 or 52", BLACK(64), WHITE); fade(d, t, 16.5, 1010, "Send this to someone to do it with you", SEMI(42), WHITE)
    disclaimer(d, t, 16.7, 1110, "A common savings challenge, shown as an example. Adjust the amounts to what you can afford. No interest included. Education, not financial advice. Not sponsored.")
    return img
NY_EV = [("chime", .1), ("whoosh", 2.4)] + [("tick", 3.0 + 4.2 * ((n - 1) / 51) ** (1/1.5)) for n in range(1, 53, 3)] + [("ding", 7.2), ("thud", 8.4), ("whoosh", 11.8), ("ding", 13.2), ("chime", 15.2), ("pop", 15.8)]

# ------------------------------------------------ 27 Dec: hotel deposit, debit or credit
BLUE = (86, 140, 220)
def pcard(d, cx, cy, label, col, k=1.0):
    w, h = 205, 130
    d.rounded_rectangle([cx - w, cy - h, cx + w, cy + h], radius=26, fill=mix(INK, col, k))
    d.rounded_rectangle([cx - w + 32, cy - h + 44, cx - w + 100, cy - h + 94], radius=10, fill=mix(INK, (236, 206, 130), k))
    d.text((cx - w + 32, cy + 38), label, font=BLACK(60), fill=mix(INK, WHITE, k))
def deposit(t):
    img, d = bg(t, ""); wob = 10 * math.sin(t * 6)
    if t < 4.8:
        center_text(d, 290, "Hotel check-in deposit:", BLACK(int(80 * (pop(t, 0) if t > .02 else .95))), WHITE)
        center_text(d, 395, "DEBIT or CREDIT?", P(t, 0, 100, True), GOLD)
        pcard(d, 310, 700 + wob, "DEBIT", BLUE); pcard(d, 770, 700 - wob, "CREDIT", (190, 72, 66))
        if t < 1.9: center_text(d, 930, "One freezes your own cash.", BOLD(54), WHITE)
        else: center_text(d, 900, "Pick before 0", BLACK(64), WHITE); timer(d, min(2.99, t - 1.9), 1020)
        return img
    if t < 11.4:
        center_text(d, 285, "S$200 a night x 3 nights", P(t, 4.8, 70), WHITE); center_text(d, 380, "S$600 deposit. You have S$1,000 cash.", SEMI(44), MUTED)
        for cx, lab, col, t0 in ((310, "DEBIT", BLUE, 5.4), (770, "CREDIT", (190, 72, 66), 7.8)):
            deb = lab == "DEBIT"; on = t > t0 + .5
            box(d, [cx - 215, 470, cx + 215, 1130], 1, (RED if deb else GREEN) if on else LINE, w=8); mid(d, cx, 505, lab, BLACK(64), mix(col, WHITE, .35))
            mid(d, cx, 610, "Cash you can use", SEMI(38), WHITE)
            cash = 1000 - 600 * ease((t - t0 - .5) / .9) if deb else 1000
            mid(d, cx, 670, f"S${int(cash):,}", BLACK(92), (RED if deb and on else GREEN))
            d.rounded_rectangle([cx - 170, 810, cx + 170, 846], radius=18, fill=LINE); d.rounded_rectangle([cx - 170, 810, cx - 170 + 340 * cash / 1000, 846], radius=18, fill=RED if deb and on else GREEN)
            if on:
                for j, ln in enumerate(("S$600 of your", "money is stuck") if deb else ("S$600 of your limit", "is held instead")): mid(d, cx, 905 + j * 56, ln, BOLD(38), WHITE)
        if t > 9.6: center_text(d, 1190, "Same deposit. Different pocket.", P(t, 9.6, 58), GOLD)
        return img
    if t < 15.4:
        center_text(d, 285, "When is it released?", P(t, 11.4, 88), WHITE)
        n = int(14 * ease((t - 11.8) / 1.6)) if t > 11.8 else 0
        for i in range(14):
            x, y = 118 + (i % 7) * 122, 440 + (i // 7) * 132; on = i < n
            d.rounded_rectangle([x, y, x + 106, y + 112], radius=22, fill=(GOLD if i >= 6 else RED) if on else CARD); mid(d, x + 53, y + 28, str(i + 1), BLACK(48), INK if on else MUTED)
        fade(d, t, 12.6, 745, "7 to 14 working days after check-out", BLACK(52), GOLD); fade(d, t, 12.8, 820, "for credit card holds at one Singapore hotel", SEMI(40), MUTED)
        k = ease((t - 13.6) / .4)
        if k > 0: box(d, [90, 930, 990, 1100], k, GREEN); center_text(d, 955, "No credit card?", SEMI(42), mix(CARD, WHITE, k)); center_text(d, 1015, "Ask if a cash deposit is ok", BLACK(54), mix(CARD, WHITE, k))
        return img
    center_text(d, 310, "Did you pick right?", P(t, 15.4, 96), WHITE); fade(d, t, 15.7, 440, "Comment DEBIT or CREDIT", BLACK(60), GOLD)
    fade(d, t, 16.0, 540, "Send this to your travel kaki", SEMI(46), WHITE)
    pcard(d, 310, 800 + wob, "DEBIT", BLUE, ease((t - 15.6) / .4)); pcard(d, 770, 800 - wob, "CREDIT", (190, 72, 66), ease((t - 15.7) / .4))
    disclaimer(d, t, 16.3, 1010, "Illustrative amounts. Policies vary by hotel, card and bank, so check their T&Cs. A hold also lowers your credit limit. Info as of 24 Dec 2026. Education, not financial advice. Not sponsored.")
    return img
DEP_EV = [("tick", 1.9 + s) for s in range(3)] + [("whoosh", 4.8), ("thud", 5.9), ("ding", 8.3), ("pop", 9.6), ("whoosh", 11.4)] + [("tick", 11.8 + i * .13) for i in range(12)] + [("pop", 13.6), ("chime", 15.4)]

REELS = {"deposit": (deposit, 19.6, DEP_EV, 118), "fare": (fare, 18.8, FARE_EV, 116), "often": (often, OC + 4.9, OFT_EV, 122), "newyear": (newyear, 20.0, NY_EV, 124)}
if __name__ == "__main__":
    name, out = sys.argv[1:3]; fn, total, ev, bpm = REELS[name]
    if len(sys.argv) > 3:
        ts = {"deposit": [0, 3, 6.6, 9, 10.8, 13, 15, 19.3], "fare": [0, 1.8, 5, 7.5, 9.5, 12, 14, 18.5], "often": [0, 2.9, 5.6, 9.9, 11.5, 14.2, 16, 19.4], "newyear": [0, 1.5, 5.5, 8.2, 10.5, 12.2, 14.5, 19.5]}[name]
        sh = Image.new("RGB", (8 * 270, 480))
        for i, tt in enumerate(ts): sh.paste(fn(tt).resize((270, 480)), (i * 270, 0))
        sh.save(out); sys.exit()
    v, a = f"/tmp/{name}_v.mp4", f"/tmp/{name}_a.wav"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", v], stdin=subprocess.PIPE)
    for i in range(int(total * FPS)): p.stdin.write(fn(i / FPS).tobytes())
    p.stdin.close(); p.wait(); audio(a, total, ev, bpm)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], check=True)
    print("done", name, total)
