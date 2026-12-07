"""'4 miles or 0.4?' - a game-show Reel for Citi Rewards. Renders frames with PIL, pipes to ffmpeg."""
import math, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
INK, CARD, LINE = (15, 42, 34), (22, 53, 43), (42, 74, 63)
GOLD, GREEN, RED, MUTED, WHITE = (242, 181, 68), (46, 184, 114), (226, 92, 80), (168, 189, 180), (255, 255, 255)
F = "/usr/share/fonts/opentype/inter/"
def font(name, s): return ImageFont.truetype(F + name, s)
BLACK = lambda s: font("InterDisplay-Black.otf", s)
BOLD = lambda s: font("Inter-Bold.otf", s)
SEMI = lambda s: font("Inter-SemiBold.otf", s)
REG = lambda s: font("Inter-Medium.otf", s)

ROUNDS = [  # (label line 1, line 2, icon, answer_is_4, reason)
    ("Food delivery order", "card saved in the app", "bag", True, "Online purchase, so it earns the bonus."),
    ("Sneakers at an apparel store", "tapped in person", "shoe", True, "Shoes, clothes and bags at apparel and department stores earn 4 mpd, even in-store."),
    ("Dinner at a restaurant", "tapped in person", "fork", False, "In-store dining isn't a bonus category."),
    ("Flight on an airline website", "paid online by card", "plane", False, "Travel bookings are excluded, even online."),
    ("Online shop checkout", "mobile wallet, in-app", "phone", False, "In-app mobile wallet payments are excluded."),
]
INTRO, ROUND, OUTRO = 2.6, 5.4, 6.4
TOTAL = INTRO + ROUND * len(ROUNDS) + OUTRO

ease = lambda x: 1 - (1 - max(0, min(1, x))) ** 3
def back(x):
    x = max(0, min(1, x)); c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
clamp = lambda x: max(0, min(1, x))

def center_text(d, y, text, f, fill, x0=90, x1=990):
    w = d.textlength(text, font=f); d.text(((x0 + x1 - w) / 2, y), text, font=f, fill=fill)

def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = word
    return lines + [cur]

def mix(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def icon(d, kind, cx, cy, s, col):
    w = max(6, s // 9)
    if kind == "bag":
        d.rounded_rectangle([cx - s*.42, cy - s*.18, cx + s*.42, cy + s*.48], radius=s*.08, outline=col, width=w)
        d.arc([cx - s*.2, cy - s*.5, cx + s*.2, cy - s*.02], 180, 360, fill=col, width=w)
    elif kind == "shoe":
        d.polygon([(cx - s*.5, cy + s*.3), (cx - s*.5, cy - s*.25), (cx - s*.15, cy - s*.25), (cx + s*.05, cy - s*.02),
                   (cx + s*.45, cy + s*.08), (cx + s*.55, cy + s*.3)], outline=col, width=w)
        d.line([(cx - s*.5, cy + s*.18), (cx + s*.53, cy + s*.18)], fill=col, width=w)
    elif kind == "fork":
        for dx in (-.12, 0, .12): d.line([(cx - s*.25 + dx*s, cy - s*.5), (cx - s*.25 + dx*s, cy - s*.15)], fill=col, width=w)
        d.arc([cx - s*.4, cy - s*.35, cx - s*.1, cy - s*.05], 0, 180, fill=col, width=w)
        d.line([(cx - s*.25, cy - s*.1), (cx - s*.25, cy + s*.5)], fill=col, width=w)
        d.pieslice([cx + s*.05, cy - s*.5, cx + s*.45, cy + s*.1], 270, 90, outline=col, width=w)
        d.line([(cx + s*.25, cy), (cx + s*.25, cy + s*.5)], fill=col, width=w)
    elif kind == "plane":
        p = [(0, -.55), (.07, -.15), (.5, .1), (.5, .2), (.07, .08), (.06, .38), (.18, .5), (-.18, .5), (-.06, .38),
             (-.07, .08), (-.5, .2), (-.5, .1), (-.07, -.15)]
        d.polygon([(cx + x*s, cy + y*s) for x, y in p], outline=col, width=w)
    elif kind == "phone":
        d.rounded_rectangle([cx - s*.28, cy - s*.5, cx + s*.28, cy + s*.5], radius=s*.1, outline=col, width=w)
        d.line([(cx - s*.08, cy + s*.38), (cx + s*.08, cy + s*.38)], fill=col, width=w)

def brand(d, y=200):
    d.ellipse([90, y + 4, 112, y + 26], fill=GOLD)
    d.text((126, y), "CARDS & CENTS", font=BOLD(30), fill=WHITE)
    t = "THE CARD FILES #2"; f = BOLD(26); d.text((990 - d.textlength(t, font=f), y + 3), t, font=f, fill=MUTED)

def mini_card(img, cx, cy, w, rot=0):
    h = int(w * 0.63); c = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); cd = ImageDraw.Draw(c)
    cd.rounded_rectangle([20, 20, 20 + w, 20 + h], radius=w // 18, fill=CARD, outline=LINE, width=4)
    cd.rounded_rectangle([20 + w*.08, 20 + h*.14, 20 + w*.22, 20 + h*.36], radius=10, fill=GOLD)
    cd.text((20 + w*.08, 20 + h*.62), "Citi Rewards", font=BLACK(int(w * .09)), fill=WHITE)
    cd.text((20 + w*.08, 20 + h*.8), "illustration", font=REG(int(w * .04)), fill=MUTED)
    c = c.rotate(rot, resample=Image.BICUBIC, expand=True)
    img.paste(c, (int(cx - c.width / 2), int(cy - c.height / 2)), c)

def pill(d, box, text, state, pulse=0):
    # state: idle / right / wrong
    x0, y0, x1, y1 = box
    if state == "right": fill, out, tc = GREEN, GREEN, WHITE
    elif state == "wrong": fill, out, tc = (25, 48, 40), LINE, (90, 120, 108)
    else: fill, out, tc = CARD, mix(LINE, GOLD, pulse), WHITE
    d.rounded_rectangle(box, radius=(y1 - y0) // 2, fill=fill, outline=out, width=6)
    f = BLACK(78); tw = d.textlength(text, font=f)
    d.text(((x0 + x1 - tw) / 2, (y0 + y1) / 2 - 48), text, font=f, fill=tc)

def frame(t, score_miles):
    img = Image.new("RGB", (W, H), INK); d = ImageDraw.Draw(img)
    # subtle moving glow
    g = Image.new("L", (W, H), 0); gd = ImageDraw.Draw(g)
    gx = 540 + 220 * math.sin(t * 0.6); gd.ellipse([gx - 520, 520, gx + 520, 1560], fill=38)
    g = g.filter(ImageFilter.GaussianBlur(160)); img.paste(Image.new("RGB", (W, H), (40, 110, 80)), (0, 0), g); d = ImageDraw.Draw(img)
    brand(d)

    if t < INTRO:
        a = .85 + .15 * back(t / 0.35)
        mini_card(img, 540, 660 - 40 * (1 - ease(t / 0.6)), int(560 * (.8 + .2 * ease(t / 0.5))), rot=-8 + 3 * math.sin(t * 3))
        d = ImageDraw.Draw(img)
        f = BLACK(int(150 * max(.05, a))); center_text(d, 960, "4 MILES", f, GOLD)
        f2 = BLACK(int(110 * (.85 + .15 * back(t / .35)))); center_text(d, 1120, "OR 0.4?", f2, WHITE)
        if t > .8:
            center_text(d, 1290, "5 swipes. Guess before the timer hits 0.", SEMI(40), mix(INK, MUTED, ease((t - .8) / .4)))
            center_text(d, 1350, "Can you get 5/5?", SEMI(40), mix(INK, WHITE, ease((t - 1.1) / .4)))
        return img, score_miles

    t2 = t - INTRO; r = int(t2 // ROUND)
    if r < len(ROUNDS):
        lt = t2 - r * ROUND; l1, l2, ic, is4, why = ROUNDS[r]
        # score bar
        d.rounded_rectangle([90, 270, 990, 340], radius=35, fill=CARD)
        for i in range(5):
            col = GOLD if i < r or (i == r and lt > 3.4) else (i == r and WHITE or LINE)
            d.rounded_rectangle([110 + i * 54, 293, 150 + i * 54, 317], radius=12, fill=col)
        sm = sum(200 if ROUNDS[k][3] else 20 for k in range(r)) + (int((200 if is4 else 20) * ease((lt - 3.5) / .8)) if lt > 3.5 else 0)
        s = f"{sm} miles"; f = BOLD(36); d.text((970 - d.textlength(s, font=f), 283), s, font=f, fill=GOLD)
        # transaction tile slides in
        x = 90 + 1100 * (1 - ease(lt / .45))
        d.rounded_rectangle([x, 400, x + 900, 850], radius=40, fill=CARD, outline=LINE, width=4)
        d.ellipse([x + 50, 470, x + 250, 670], fill=(30, 70, 56)); icon(d, ic, x + 150, 570, 120, GOLD)
        d.text((x + 290, 455), f"ROUND {r + 1}", font=BOLD(28), fill=GOLD)
        yy = 500
        for ln in wrap(d, l1, BLACK(54), 560): d.text((x + 290, yy), ln, font=BLACK(54), fill=WHITE); yy += 64
        for ln in wrap(d, l2, SEMI(36), 560): d.text((x + 290, yy + 6), ln, font=SEMI(36), fill=MUTED); yy += 44
        d.text((x + 50, 750), "S$50 on Citi Rewards", font=BOLD(40), fill=WHITE)
        # timer
        if lt < 3.4:
            rem = 3.4 - max(.4, lt); n = max(1, math.ceil(rem / 1.0)) if lt > .4 else 3
            frac = clamp((lt - .4) / 3.0)
            d.ellipse([440, 880, 640, 1080], outline=LINE, width=14)
            d.arc([440, 880, 640, 1080], -90, -90 + 360 * (1 - frac), fill=GOLD if n > 1 else RED, width=14)
            pop = 1 + .25 * max(0, 1 - ((lt - .4) % 1.0) / .25) if lt > .4 else 1
            f = BLACK(int(96 * pop)); center_text(d, 980 - 58 * pop, str(n), f, WHITE)
        else:
            rt = lt - 3.4
            earned = "+200 miles" if is4 else "+20 miles"
            f = BLACK(int(92 * max(.05, back(rt / .35)))); center_text(d, 925, earned, f, GREEN if is4 else GOLD)
        # options
        pulse = .5 + .5 * math.sin(lt * 8)
        st4 = st04 = "idle"
        if lt >= 3.4: st4, st04 = ("right", "wrong") if is4 else ("wrong", "right")
        pill(d, [90, 1130, 520, 1300], "4 mpd", st4, pulse)
        pill(d, [560, 1130, 990, 1300], "0.4 mpd", st04, pulse)
        if lt >= 3.6:
            c = mix(INK, WHITE, ease((lt - 3.6) / .35)); yy = 1345
            for ln in wrap(d, why, SEMI(42), 880): center_text(d, yy, ln, SEMI(42), c); yy += 56
        if r == 0 and lt < 3.4 and lt > .5:
            center_text(d, 1350, "Pause if you need more time", REG(34), MUTED)
        if lt > ROUND - 1 / FPS: score_miles += 200 if is4 else 20
        return img, score_miles

    ot = t2 - ROUND * len(ROUNDS)
    center_text(d, 330, "Same S$250 on one card:", SEMI(44), MUTED)
    f = BLACK(int(150 * max(.05, back(ot / .4)))); center_text(d, 400, "460 miles", f, GOLD)
    center_text(d, 590, "Wrong category = 10x fewer miles", BOLD(44), WHITE)
    rows = [("5/5", "Citi Rewards pro"), ("3–4", "Nearly there"), ("0–2", "Send this to a friend")]
    for i, (sc, lab) in enumerate(rows):
        a = ease((ot - .6 - i * .25) / .4); y = 720 + i * 150 + 40 * (1 - a)
        d.rounded_rectangle([90, y, 990, y + 120], radius=30, fill=mix(INK, CARD, a), outline=mix(INK, LINE, a), width=4)
        d.text((130, y + 26), sc, font=BLACK(60), fill=mix(INK, GOLD, a))
        d.text((330, y + 38), lab, font=SEMI(40), fill=mix(INK, WHITE, a))
    if ot > 1.6:
        c = mix(INK, WHITE, ease((ot - 1.6) / .4)); center_text(d, 1210, "Comment your score below", BLACK(62), c)
    if ot > 2.0:
        c = mix(INK, MUTED, ease((ot - 2.0) / .4)); yy = 1320
        disc = ("Earn rates from Citibank Singapore, info as of 1 Dec 2026. Bonus capped at S$1,000 per statement month. "
                "Illustrative maths. Check Citi's T&Cs. Card shown is an illustration. Education, not financial advice. Not sponsored.")
        for ln in wrap(d, disc, REG(28), 900): center_text(d, yy, ln, REG(28), c); yy += 38
    return img, score_miles

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "game_video.mp4"
    stills = len(sys.argv) > 2
    if stills:
        sm = 0
        for i, tt in enumerate([0.1, 1.5, 4.3, 6.4, 8.1, 12.0, 30.8, 34.8]):
            # recompute score by stepping
            sm = sum((200 if ROUNDS[k][3] else 20) for k in range(len(ROUNDS)) if INTRO + (k + 1) * ROUND <= tt)
            frame(tt, sm)[0].save(f"g{i}.png")
        sys.exit()
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    sm = 0
    for i in range(int(TOTAL * FPS)):
        img, sm = frame(i / FPS, sm); p.stdin.write(img.tobytes())
    p.stdin.close(); p.wait(); print("done", TOTAL)
