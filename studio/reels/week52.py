"""Five Reels for 21-25 Dec 2026. Usage: python3 week52.py <name> <out.mp4> [stills]
names: mythfact, atm, minimum, checkout, checklist"""
import math, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from citi_game import (W, H, FPS, INK, CARD, LINE, GOLD, GREEN, RED, MUTED, WHITE, BLACK, BOLD, SEMI, REG,
                       ease, back, clamp, center_text, wrap, mix)

_glow = {}
def bg(t, label):
    k = int(t * 6)
    if k not in _glow:
        g = Image.new("L", (W // 4, H // 4), 0); gd = ImageDraw.Draw(g)
        gx = 135 + 55 * math.sin(k / 6 * 0.8); gd.ellipse([gx - 130, 130, gx + 130, 390], fill=38)
        g = g.filter(ImageFilter.GaussianBlur(40)).resize((W, H))
        base = Image.new("RGB", (W, H), INK); base.paste(Image.new("RGB", (W, H), (40, 110, 80)), (0, 0), g)
        _glow.clear(); _glow[k] = base
    img = _glow[k].copy(); d = ImageDraw.Draw(img)
    d.ellipse([90, 204, 112, 226], fill=GOLD); d.text((126, 200), "CARDS & CENTS", font=BOLD(30), fill=WHITE)
    f = BOLD(26); d.text((990 - d.textlength(label, font=f), 203), label, font=f, fill=MUTED)
    return img, d

def pop(t, t0, base=1.0):
    return base * (.85 + .15 * min(1.12, back((t - t0) / .32)))

def fade(d, t, t0, y, text, font, col, dur=.35):
    center_text(d, y, text, font, mix(INK, col, ease((t - t0) / dur)))

def para(d, t, t0, y, text, font, col, width=880, lh=None):
    lh = lh or int(font.size * 1.3)
    for ln in wrap(d, text, font, width):
        fade(d, t, t0, y, ln, font, col); y += lh
    return y

def timer(d, lt, cy, total=3.0):
    n = max(1, 3 - int(lt)); p = 1 + .3 * max(0, 1 - (lt % 1.0) / .25)
    d.ellipse([440, cy, 640, cy + 200], outline=LINE, width=14)
    d.arc([440, cy, 640, cy + 200], -90, -90 + 360 * (1 - lt / total), fill=GOLD if n > 1 else RED, width=14)
    center_text(d, cy + 100 - 58 * p, str(n), BLACK(int(96 * p)), WHITE)

def pill(d, box, text, state, pulse=0, size=72):
    x0, y0, x1, y1 = box
    if state == "right": fill, out, tc = GREEN, GREEN, WHITE
    elif state == "wrong": fill, out, tc = (25, 48, 40), LINE, (90, 120, 108)
    else: fill, out, tc = CARD, mix(LINE, GOLD, pulse), WHITE
    d.rounded_rectangle(box, radius=(y1 - y0) // 2, fill=fill, outline=out, width=6)
    f = BLACK(size); tw = d.textlength(text, font=f); d.text(((x0 + x1 - tw) / 2, (y0 + y1) / 2 - size * .62), text, font=f, fill=tc)

def bar(d, t, t0, y, label, sub, val, vmax, col, valtxt):
    k = ease((t - t0) / .45)
    if k <= 0: return
    d.text((90, y), label, font=BLACK(50), fill=mix(INK, col, k))
    if sub: d.text((90, y + 60), sub, font=SEMI(34), fill=mix(INK, MUTED, k))
    bw = 820 * val / vmax * ease((t - t0 - .15) / .7)
    d.rounded_rectangle([90, y + 108, 90 + max(30, bw), y + 156], radius=24, fill=mix(INK, col, k))
    d.text((110 + max(30, bw), y + 110), valtxt, font=BOLD(40), fill=mix(INK, WHITE, k))

def disclaimer(d, t, t0, y, text):
    para(d, t, t0, y, text, REG(30), MUTED, 860, 42)

# ---------------------------------------------------------------- 1. Myth or fact
MF = [("Paying in SGD overseas is cheaper", False, "The shop sets its own rate, and your bank can still add a fee."),
      ("Cash advances have no interest-free period", True, "Interest starts the day you withdraw (DBS: 28.5% a year, daily)."),
      ("Paying the minimum keeps you interest-free", False, "Whatever you don't pay in full gets charged interest."),
      ("Missing the due date can cost S$100", True, "DBS charges S$100 if the minimum isn't paid on time.")]
MF_INTRO, MF_R, MF_TOTAL = 1.8, 3.9, 1.8 + 3.9 * 4 + 3.6
def mythfact(t):
    img, d = bg(t, "MYTH OR FACT")
    if t < MF_INTRO:
        center_text(d, 360, "MYTH", BLACK(int(150 * pop(t, 0, 1) if t > .02 else 140)), RED)
        center_text(d, 520, "or FACT?", BLACK(int(130 * pop(t, .15))), GREEN)
        fade(d, t, .5, 720, "4 credit card beliefs. 2 seconds each.", SEMI(42), WHITE)
        fade(d, t, .8, 790, "Keep score.", BOLD(46), GOLD)
        return img
    tt = t - MF_INTRO; r = int(tt // MF_R)
    if r < len(MF):
        lt = tt - r * MF_R; claim, fact, why = MF[r]
        d.text((90, 290), f"{r + 1}/4", font=BOLD(36), fill=GOLD)
        x = 90 + 1000 * (1 - ease(lt / .35))
        d.rounded_rectangle([x, 360, x + 900, 700], radius=40, fill=CARD, outline=LINE, width=4)
        yy = 410
        for ln in wrap(d, f"\u201c{claim}\u201d", BLACK(62), 800): d.text((x + 50, yy), ln, font=BLACK(62), fill=WHITE); yy += 76
        st_m = st_f = "idle"
        if lt >= 2.4: st_m, st_f = ("wrong", "right") if fact else ("right", "wrong")
        pill(d, [90, 760, 520, 920], "MYTH", st_m, .5 + .5 * math.sin(lt * 8))
        pill(d, [560, 760, 990, 920], "FACT", st_f, .5 + .5 * math.sin(lt * 8))
        if lt < 2.4: timer(d, (lt - .4) * 1.5 if lt > .4 else 0, 980)
        else: para(d, t, MF_INTRO + r * MF_R + 2.6, 990, why, SEMI(44), WHITE)
        return img
    lt = tt - MF_R * len(MF)
    center_text(d, 380, "How many did", BLACK(int(84 * pop(t, MF_INTRO + MF_R * 4))), WHITE)
    center_text(d, 480, "you get right?", BLACK(int(84 * pop(t, MF_INTRO + MF_R * 4))), GOLD)
    fade(d, t, MF_INTRO + MF_R * 4 + .4, 620, "Comment your score /4", BLACK(60), WHITE)
    disclaimer(d, t, MF_INTRO + MF_R * 4 + .8, 800, "Fees and rates from DBS Singapore's card terms, info as of 20 Dec 2026. Other banks vary, so check your bank's T&Cs. Education, not financial advice. Not sponsored.")
    return img
MF_EVENTS = [("whoosh", MF_INTRO + i * MF_R) for i in range(4)] + [("tick", MF_INTRO + i * MF_R + .4 + s / 1.5) for i in range(4) for s in range(3)] + [("ding", MF_INTRO + i * MF_R + 2.4) for i in range(4)] + [("chime", MF_INTRO + 4 * MF_R)]

# ---------------------------------------------------------------- 2. Overseas ATM
AT = dict(total=19.5)
def atm(t):
    img, d = bg(t, "TRAVEL TRAP")
    if t < 2.4:
        center_text(d, 330, "Withdrawing cash", BLACK(int(88 * pop(t, 0, 1) if t > .02 else 80)), WHITE)
        center_text(d, 435, "overseas with your", BLACK(88), WHITE)
        center_text(d, 540, "CREDIT card?", BLACK(int(96 * pop(t, .15))), GOLD)
        fade(d, t, .6, 720, "That's a cash advance. Here's the bill.", SEMI(42), WHITE)
        return img
    if t < 12.4:
        lt = t - 2.4
        center_text(d, 300, "Withdraw S$300 of yen", BLACK(64), WHITE)
        fade(d, t, 2.5, 385, "illustrative, DBS credit card", SEMI(36), MUTED)
        bar(d, t, 3.0, 480, "Cash advance fee", "8% or S$15, whichever is higher", 24, 40, RED, "S$24")
        bar(d, t, 5.0, 700, "Interest from day one", "28.5% a year, daily; repaid in 30 days", 7.03, 40, RED, "S$7.03")
        if t > 7.4:
            k = ease((t - 7.4) / .4)
            d.rounded_rectangle([90, 940, 990, 1160], radius=36, fill=mix(INK, CARD, k), outline=mix(INK, GOLD, k), width=5)
            center_text(d, 965, "About S$31 to get S$300", BLACK(60), mix(INK, WHITE, k))
            center_text(d, 1050, "and no interest-free period", SEMI(40), mix(INK, MUTED, k))
        fade(d, t, 9.2, 1230, "Before any foreign currency fee.", SEMI(40), WHITE)
        return img
    if t < 16.0:
        center_text(d, 380, "Need cash overseas?", BLACK(int(78 * pop(t, 12.4))), WHITE)
        para(d, t, 12.9, 520, "Check your bank's fees for overseas ATM withdrawals first. A credit card usually isn't the cheap option.", BOLD(48), GOLD)
        return img
    center_text(d, 380, "Send this to the friend", BLACK(int(72 * pop(t, 16.0))), WHITE)
    center_text(d, 470, "you're travelling with", BLACK(72), GOLD)
    disclaimer(d, t, 16.5, 660, "Illustrative maths. Fees from DBS Singapore's cash advance page, info as of 20 Dec 2026. Other banks vary, so check your bank's T&Cs. Education, not financial advice. Not sponsored.")
    return img
ATM_EVENTS = [("whoosh", 2.4), ("pop", 3.0), ("pop", 5.0), ("thud", 7.4), ("whoosh", 12.4), ("whoosh", 16.0)]

# ---------------------------------------------------------------- 3. Minimum payment
def minimum(t):
    img, d = bg(t, "MONEY TRAP")
    if t < 2.4:
        center_text(d, 330, "\u201cJust pay the", BLACK(int(92 * pop(t, 0, 1) if t > .02 else 86)), WHITE)
        center_text(d, 440, "minimum lah.\u201d", BLACK(int(92 * pop(t, .1))), GOLD)
        fade(d, t, .6, 620, "Here's what that costs on S$1,000.", SEMI(44), WHITE)
        return img
    if t < 12.8:
        lt = t - 2.4; months = min(12, max(0, int((lt - 1.0) / .55) + 1)) if lt > 1.0 else 0
        center_text(d, 300, "S$1,000 left unpaid", BLACK(66), WHITE)
        fade(d, t, 2.5, 385, "at 27.8% a year, illustrative", SEMI(38), MUTED)
        center_text(d, 520, f"Month {months}", BLACK(70), GOLD if months else MUTED)
        total = 23.17 * months
        center_text(d, 640, f"S${total:,.0f}", BLACK(170), RED if months else MUTED)
        center_text(d, 840, "of interest", SEMI(44), WHITE)
        d.rounded_rectangle([90, 940, 990, 975], radius=17, fill=CARD)
        d.rounded_rectangle([90, 940, 90 + 900 * months / 12, 975], radius=17, fill=RED)
        if lt > 8.0: para(d, t, 10.4, 1040, "About S$23 a month if the balance stays at S$1,000.", BOLD(44), WHITE)
        return img
    if t < 16.0:
        center_text(d, 380, "Pay in full.", BLACK(int(100 * pop(t, 12.8))), GREEN)
        center_text(d, 500, "Then chase rewards.", BLACK(84), WHITE)
        fade(d, t, 13.4, 660, "No card's cashback beats 27.8% interest.", SEMI(42), MUTED)
        return img
    center_text(d, 380, "Send this to the friend", BLACK(int(72 * pop(t, 16.0))), WHITE)
    center_text(d, 470, "who \u201cjust pays the minimum\u201d", BLACK(64), GOLD)
    disclaimer(d, t, 16.5, 660, "Illustrative maths: S$1,000 x 27.8% / 12. Rate from DBS Singapore's card terms, info as of 20 Dec 2026; rates vary by bank. Check your bank's T&Cs. Education, not financial advice. Not sponsored.")
    return img
MIN_EVENTS = [("whoosh", 2.4)] + [("tick", 3.4 + i * .55) for i in range(12)] + [("thud", 10.4), ("chime", 12.8), ("whoosh", 16.0)]

# ---------------------------------------------------------------- 4. Online checkout
def browser(d, y, sel=None, pulse=0):
    d.rounded_rectangle([110, y, 970, y + 600], radius=30, fill=(236, 242, 239))
    d.rounded_rectangle([110, y, 970, y + 70], radius=30, fill=(206, 218, 212)); d.rectangle([110, y + 40, 970, y + 70], fill=(206, 218, 212))
    for i, c in enumerate([(230, 110, 100), (240, 190, 90), (110, 190, 120)]): d.ellipse([140 + i * 40, y + 22, 164 + i * 40, y + 46], fill=c)
    d.text((160, y + 110), "Checkout", font=BLACK(52), fill=(20, 40, 32))
    d.text((160, y + 185), "Order total: USD 200.00", font=SEMI(38), fill=(60, 80, 72))
    d.text((160, y + 255), "Pay in:", font=BOLD(36), fill=(60, 80, 72))
    for i, lab in enumerate(["SGD 287.68", "USD 200.00"]):
        bx = 160 + i * 400; by = y + 315; good = lab.startswith("USD")
        if sel: fill, tc = ((GREEN, WHITE) if good else ((205, 215, 210), (140, 150, 145)))
        else: fill, tc = (WHITE, (20, 40, 32))
        d.rounded_rectangle([bx, by, bx + 360, by + 120], radius=22, fill=fill, outline=mix((150, 170, 160), GOLD, pulse) if not sel else fill, width=5)
        f = BLACK(44); w = d.textlength(lab, font=f); d.text((bx + 180 - w / 2, by + 34), lab, font=f, fill=tc)
    d.rounded_rectangle([160, y + 480, 920, y + 560], radius=40, fill=(30, 50, 42))
    center_text(d, y + 494, "Place order", BOLD(40), WHITE, 160, 920)
def checkout(t):
    img, d = bg(t, "TRAVEL TRAP, ONLINE")
    pulse = .5 + .5 * math.sin(t * 9)
    if t < 1.8:
        center_text(d, 290, "That \u201cPay in SGD\u201d button", BLACK(int(70 * pop(t, 0, 1) if t > .02 else 66)), WHITE)
        center_text(d, 380, "at online checkout?", BLACK(70), GOLD)
        browser(d, 520, None, pulse)
        return img
    if t < 4.8:
        center_text(d, 290, "Which would you tap?", BLACK(72), WHITE)
        browser(d, 420, None, pulse); timer(d, t - 1.8, 1080)
        return img
    if t < 7.0:
        center_text(d, 290, "Tap the USD price.", BLACK(int(84 * pop(t, 4.8))), GREEN)
        browser(d, 420, "USD")
        para(d, t, 5.3, 1080, "Paying in SGD on an overseas site is the same trap as at the till: the site picks the exchange rate.", BOLD(42), WHITE)
        return img
    if t < 14.0:
        center_text(d, 290, "Same USD 200 order", BLACK(64), WHITE)
        fade(d, t, 7.1, 375, "illustrative, DBS card fees", SEMI(36), MUTED)
        bar(d, t, 7.4, 470, "Pay in USD", "card FX fee, up to 3.25%", 8.83, 30, GREEN, "about S$8.80")
        bar(d, t, 8.6, 690, "Pay in SGD", "site's rate (6% markup assumed) + 2.8% DCC fee", 24.34, 30, RED, "about S$24.30")
        if t > 10.4:
            k = ease((t - 10.4) / .4)
            d.rounded_rectangle([90, 930, 990, 1110], radius=36, fill=mix(INK, CARD, k), outline=mix(INK, GOLD, k), width=5)
            center_text(d, 960, "Almost 3x the cost", BLACK(64), mix(INK, WHITE, k))
            center_text(d, 1040, "for clicking the familiar currency", SEMI(38), mix(INK, MUTED, k))
        fade(d, t, 11.6, 1180, "At USD 1 = S$1.357 (illustrative).", REG(32), MUTED)
        return img
    if t < 16.6:
        center_text(d, 400, "Overseas site?", BLACK(int(90 * pop(t, 14.0))), WHITE)
        center_text(d, 510, "Pay in its currency.", BLACK(90), GOLD)
        return img
    center_text(d, 380, "Send this to your", BLACK(int(72 * pop(t, 16.6))), WHITE)
    center_text(d, 470, "online-shopping friend", BLACK(72), GOLD)
    disclaimer(d, t, 17.1, 660, "Illustrative maths; markups and rates vary. Fees from DBS Singapore's card fees page, info as of 20 Dec 2026. Other banks vary, so check your bank's T&Cs. Education, not financial advice. Not sponsored.")
    return img
CO_EVENTS = [("tick", 1.8 + s) for s in range(3)] + [("ding", 4.8), ("pop", 7.4), ("pop", 8.6), ("thud", 10.4), ("whoosh", 14.0), ("whoosh", 16.6)]

# ---------------------------------------------------------------- 5. Year-end checklist
CL = ["Check if any points or miles expire soon",
      "Check when each card's annual fee is due",
      "Set autopay to the full statement balance",
      "Top up your emergency fund",
      "Match each spend to the right card for 2027"]
def checklist(t):
    img, d = bg(t, "YEAR-END CHECK")
    if t < 2.0:
        center_text(d, 340, "5 money checks", BLACK(int(96 * pop(t, 0, 1) if t > .02 else 90)), WHITE)
        center_text(d, 455, "before 2027", BLACK(int(96 * pop(t, .12))), GOLD)
        fade(d, t, .6, 620, "How many can you tick?", BOLD(48), WHITE)
        return img
    if t < 15.0:
        center_text(d, 290, "How many can you tick?", BLACK(60), WHITE)
        for i, item in enumerate(CL):
            t0 = 2.3 + i * 2.2; k = ease((t - t0) / .35)
            if k <= 0: continue
            y = 400 + i * 200
            d.rounded_rectangle([90, y, 990, y + 170], radius=34, fill=mix(INK, CARD, k), outline=mix(INK, LINE, k), width=4)
            tk = t - t0 - 1.0
            box = [130, y + 50, 200, y + 120]
            d.rounded_rectangle(box, radius=16, outline=mix(INK, GOLD, k), width=6, fill=GREEN if tk > 0 else None)
            if tk > 0:
                s = min(1, tk / .25)
                d.line([(145, y + 85), (160, y + 85 + 18 * s)], fill=WHITE, width=10)
                if s >= 1: d.line([(160, y + 103), (160 + 28 * min(1, (tk - .25) / .2), y + 103 - 40 * min(1, (tk - .25) / .2))], fill=WHITE, width=10)
            yy = y + 40
            ls = wrap(d, item, BOLD(42), 740)
            if len(ls) == 1: yy = y + 60
            for ln in ls: d.text((230, yy), ln, font=BOLD(42), fill=mix(INK, WHITE, k)); yy += 52
        return img
    center_text(d, 380, "Comment how many", BLACK(int(76 * pop(t, 15.0))), WHITE)
    center_text(d, 470, "you ticked /5", BLACK(76), GOLD)
    fade(d, t, 15.5, 600, "Merry Christmas from Cards & Cents", SEMI(44), WHITE)
    disclaimer(d, t, 15.9, 760, "General checklist, not tailored to you. Fee waivers and point expiry depend on each bank's T&Cs. Education, not financial advice. Not sponsored.")
    return img
CL_EVENTS = [("pop", 2.3 + i * 2.2) for i in range(5)] + [("ding", 3.3 + i * 2.2) for i in range(5)] + [("chime", 15.0)]

REELS = {"mythfact": (mythfact, MF_TOTAL, MF_EVENTS, 118), "atm": (atm, 19.5, ATM_EVENTS, 112), "minimum": (minimum, 19.5, MIN_EVENTS, 104),
         "checkout": (checkout, 20.0, CO_EVENTS, 120), "checklist": (checklist, 19.0, CL_EVENTS, 108)}

def audio(path, total, events, bpm):
    sr = 44100; n = int(sr * total); out = np.zeros(n); rng = np.random.default_rng(7)
    def put(sig, t, amp):
        i = int(t * sr); m = min(len(sig), n - i)
        if m > 0: out[i:i + m] += amp * sig[:m]
    def tone(f, dur, dec): tt = np.arange(int(sr * dur)) / sr; return np.sin(2 * np.pi * f * tt) * np.exp(-tt * dec)
    note = lambda m: 440 * 2 ** ((m - 69) / 12)
    beat = 60 / bpm; prog = [[57, 60, 64], [53, 57, 60], [55, 59, 62], [52, 55, 59]]; t = 0; k = 0
    while t < total:
        ch = prog[k % 4]
        for b in range(4):
            tb = t + b * beat; kk = np.arange(int(.2 * sr)) / sr
            put(np.sin(2 * np.pi * (50 + 70 * np.exp(-kk * 35)) * kk) * np.exp(-kk * 14), tb, .3)
            put(rng.standard_normal(int(.04 * sr)) * np.exp(-np.arange(int(.04 * sr)) / sr * 90), tb + beat / 2, .05)
            put(tone(note(ch[0] - 24), beat * .9, 3), tb, .16)
            for j, m in enumerate([ch[0] + 12, ch[2] + 12, ch[1] + 12, ch[2] + 12]): put(tone(note(m), beat * .5, 9), tb + j * beat / 4, .045)
        t += 4 * beat; k += 1
    out *= .5
    for kind, ts in events:
        if kind == "tick": put(tone(1900, .06, 60), ts, .35)
        elif kind == "ding": put(tone(note(76), .6, 5) + tone(note(79), .6, 5) + tone(note(84), .6, 4), ts, .22)
        elif kind == "pop": put(tone(note(84), .25, 18) + tone(note(91), .25, 18), ts, .25)
        elif kind == "chime":
            for j, m in enumerate([72, 76, 79, 84]): put(tone(note(m), .7, 4), ts + j * .09, .2)
        elif kind == "thud":
            th = np.arange(int(.5 * sr)) / sr; put(np.sin(2 * np.pi * 60 * th) * np.exp(-th * 8) + .5 * rng.standard_normal(len(th)) * np.exp(-th * 25), ts, .5)
        elif kind == "whoosh":
            sw = rng.standard_normal(int(.3 * sr)); put(np.convolve(sw * np.sin(np.linspace(0, np.pi, len(sw))), np.ones(30) / 30, 'same'), ts - .1, .25)
    f = int(1.2 * sr); out[-f:] *= np.linspace(1, 0, f); out = out / np.max(np.abs(out)) * .85
    dd = (out * 32767).astype(np.int16)
    with wave.open(path, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.column_stack([dd, dd]).ravel().tobytes())

if __name__ == "__main__":
    name, out = sys.argv[1], sys.argv[2]; fn, total, events, bpm = REELS[name]
    if len(sys.argv) > 3:
        ts = [0.03] + [total * x for x in (.12, .25, .4, .55, .7, .85, .97)]
        sheet = Image.new("RGB", (4 * 270, 2 * 480))
        for i, tt in enumerate(ts): sheet.paste(fn(tt).resize((270, 480)), ((i % 4) * 270, (i // 4) * 480))
        sheet.save(out); sys.exit()
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", f"/tmp/{name}_v.mp4"], stdin=subprocess.PIPE)
    for i in range(int(total * FPS)): p.stdin.write(fn(i / FPS).tobytes())
    p.stdin.close(); p.wait(); audio(f"/tmp/{name}_a.wav", total, events, bpm)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"/tmp/{name}_v.mp4", "-i", f"/tmp/{name}_a.wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
    print("done", name, total)
