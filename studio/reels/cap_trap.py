"""'The cap trap' - animated story Reel: why the 1st of the month isn't when your bonus cap resets.
Format: story with a running spend bar + plot twist. Uses helpers from citi_game.py."""
import math, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from citi_game import (W, H, FPS, INK, CARD, LINE, GOLD, GREEN, RED, MUTED, WHITE, BLACK, BOLD, SEMI, REG,
                       ease, back, clamp, center_text, wrap, mix)

LABEL = "MONEY MECHANICS"
SPENDS = [("20 Nov", 300), ("28 Nov", 500), ("4 Dec", 400), ("9 Dec", 400)]  # illustrative
# timeline (seconds)
T_HOOK, T_STORY, T_TWIST, T_RULE, T_END = 0, 3.2, 15.0, 22.0, 28.5
TOTAL = 33.0
SPEND_AT = [4.6, 6.6, 9.6, 11.6]  # when each spend lands
RESET_AT = 8.2                      # "1 Dec: cap reset!" bubble

def bg(t):
    img = Image.new("RGB", (W, H), INK)
    g = Image.new("L", (W, H), 0); gd = ImageDraw.Draw(g)
    gx = 540 + 220 * math.sin(t * 0.6); gd.ellipse([gx - 520, 520, gx + 520, 1560], fill=38)
    g = g.filter(ImageFilter.GaussianBlur(160)); img.paste(Image.new("RGB", (W, H), (40, 110, 80)), (0, 0), g)
    d = ImageDraw.Draw(img)
    d.ellipse([90, 204, 112, 226], fill=GOLD); d.text((126, 200), "CARDS & CENTS", font=BOLD(30), fill=WHITE)
    f = BOLD(26); d.text((990 - d.textlength(LABEL, font=f), 203), LABEL, font=f, fill=MUTED)
    return img, d

def stamp(img, text, cx, cy, s, col, rot=-12):
    f = BLACK(int(96 * s)); tmp = Image.new("RGBA", (900, 260), (0, 0, 0, 0)); td = ImageDraw.Draw(tmp)
    tw = td.textlength(text, font=f); x0 = (900 - tw) / 2 - 30
    td.rounded_rectangle([x0, 130 - 70 * s, x0 + tw + 60, 130 + 70 * s], radius=20, outline=col + (255,), width=10)
    td.text(((900 - tw) / 2, 130 - 58 * s), text, font=f, fill=col + (255,))
    tmp = tmp.rotate(rot, resample=Image.BICUBIC, expand=True)
    img.paste(tmp, (int(cx - tmp.width / 2), int(cy - tmp.height / 2)), tmp)

def spent_at(t):
    return sum(a for (_, a), ts in zip(SPENDS, SPEND_AT) if t >= ts + .3)

def story(img, d, t):
    lt = t - T_STORY
    center_text(d, 300, "Citi Rewards, S$1,000 bonus cap", BOLD(40), MUTED)
    # date strip 15 Nov -> 14 Dec
    x0, x1, y = 110, 970, 470
    d.rounded_rectangle([x0 - 20, y - 70, x1 + 20, y + 70], radius=30, fill=CARD)
    days = 30
    for i in range(days):
        x = x0 + (x1 - x0) * i / (days - 1)
        on = t >= T_STORY + .3 + i * 0.045
        d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(LINE if not on else MUTED))
    for lab, i in (("15 Nov", 0), ("1 Dec", 16), ("14 Dec", 29)):
        x = x0 + (x1 - x0) * i / (days - 1); f = BOLD(28); w = d.textlength(lab, font=f)
        d.text((min(max(x - w / 2, 70), 1010 - w), y + 24), lab, font=f, fill=WHITE if lab == "1 Dec" else MUTED)
    # spend pops on the strip
    idx = {"20 Nov": 5, "28 Nov": 13, "4 Dec": 19, "9 Dec": 24}
    for (lab, amt), ts in zip(SPENDS, SPEND_AT):
        if t < ts: continue
        a = back((t - ts) / .35); x = x0 + (x1 - x0) * idx[lab] / 29
        r = 16 * a; d.ellipse([x - r, y - r, x + r, y + r], fill=GOLD)
        f = BLACK(int(32 * max(.05, a))); s = f"S${amt}"; w = d.textlength(s, font=f)
        d.text((x - w / 2, y - 66), s, font=f, fill=GOLD)
    # spend bar
    spent = 0
    for (_, amt), ts in zip(SPENDS, SPEND_AT):
        spent += amt * ease((t - ts - .3) / .6) if t > ts + .3 else 0
    bx0, bx1, by = 90, 990, 700
    center_text(d, by - 90, "Bonus spend this period", SEMI(38), MUTED)
    d.rounded_rectangle([bx0, by, bx1, by + 110], radius=55, fill=CARD, outline=LINE, width=4)
    full = 1600; capx = bx0 + (bx1 - bx0) * 1000 / full
    fx = bx0 + (bx1 - bx0) * min(spent, full) / full
    if spent > 0:
        d.rounded_rectangle([bx0, by, max(bx0 + 110, min(fx, capx)), by + 110], radius=55, fill=GREEN)
    if spent > 1000:
        d.rounded_rectangle([capx - 55, by, fx, by + 110], radius=55, fill=RED)
        d.rectangle([capx - 2, by, capx + 40, by + 110], fill=RED)
    d.line([(capx, by - 20), (capx, by + 130)], fill=WHITE, width=6)
    d.text((capx - 80, by + 140), "S$1,000 cap", font=BOLD(30), fill=WHITE)
    s = f"S${int(spent):,}"; f = BLACK(64); d.text((bx0, by + 130), s, font=f, fill=WHITE)
    # thought bubble: reset!
    if RESET_AT <= t < T_TWIST:
        a = back((t - RESET_AT) / .4)
        d.rounded_rectangle([140, 980, 940, 980 + 170 * a], radius=40, fill=WHITE)
        if a > .6:
            center_text(d, 1005, "1 Dec. New month,", BLACK(52), INK)
            center_text(d, 1068, "my cap just reset!", BLACK(52), INK)
    if t >= SPEND_AT[3] + .5:
        stamp(img, "CAP HIT", 540, 1330, max(.05, min(1, back((t - SPEND_AT[3] - .5) / .3))), RED)
        d = ImageDraw.Draw(img)
        if t > SPEND_AT[3] + 1.0:
            center_text(d, 1440, "S$600 now earns 0.4 mpd, not 4", BOLD(40), mix(INK, WHITE, ease((t - SPEND_AT[3] - 1.0) / .4)))
    return img

def twist(img, d, t):
    lt = t - T_TWIST
    center_text(d, 300, "Plot twist", BOLD(40), GOLD)
    f = BLACK(int(80 * (.85 + .15 * back(lt / .35))))
    center_text(d, 370, "Citi Rewards' cap resets", f, WHITE)
    center_text(d, 460, "by STATEMENT month", f, GOLD)
    if lt > .9:
        a = ease((lt - .9) / .5)
        d.rounded_rectangle([90, 600, 990, 760], radius=34, fill=mix(INK, CARD, a))
        center_text(d, 625, "Your statement month: 15 Nov to 14 Dec", SEMI(38), mix(INK, WHITE, a))
        center_text(d, 685, "All 4 spends hit ONE cap", BOLD(40), mix(INK, GOLD, a))
    rows = [("All in one statement month", "4,240 miles", RED), ("Same S$1,600 over two", "6,400 miles", GREEN)]
    for i, (lab, val, col) in enumerate(rows):
        a = ease((lt - 2.0 - i * .6) / .45); y = 830 + i * 190 + 30 * (1 - a)
        d.rounded_rectangle([90, y, 990, y + 160], radius=34, fill=mix(INK, CARD, a), outline=mix(INK, col, a), width=5)
        d.text((130, y + 22), lab, font=SEMI(36), fill=mix(INK, MUTED, a))
        d.text((130, y + 70), val, font=BLACK(64), fill=mix(INK, col, a))
    if lt > 3.6:
        f = BLACK(int(120 * max(.05, min(1.15, back((lt - 3.6) / .35)))))
        center_text(d, 1230, "-2,160 miles", f, RED)
        if lt > 4.2: center_text(d, 1390, "Same spend. Same card. Wrong month.", BOLD(40), mix(INK, WHITE, ease((lt - 4.2) / .4)))
    return img

def rule(img, d, t):
    lt = t - T_RULE
    center_text(d, 310, "Know which month your card uses", BLACK(56), WHITE)
    cards = [("CALENDAR MONTH", "1st to month end", "e.g. HSBC Revolution", GOLD),
             ("STATEMENT MONTH", "your billing cycle", "e.g. Citi Rewards", GREEN)]
    for i, (k, a1, a2, col) in enumerate(cards):
        a = back((lt - .3 - i * .5) / .4); y = 470 + i * 330; x = 90 + 600 * (1 - ease((lt - .3 - i * .5) / .4))
        d.rounded_rectangle([x, y, x + 900, y + 280], radius=40, fill=CARD, outline=col, width=5)
        d.text((x + 50, y + 40), k, font=BOLD(32), fill=col)
        d.text((x + 50, y + 95), a1, font=BLACK(64), fill=WHITE)
        d.text((x + 50, y + 185), a2, font=SEMI(38), fill=MUTED)
    if lt > 1.6:
        c = mix(INK, WHITE, ease((lt - 1.6) / .4)); yy = 1180
        for ln in wrap(d, "Check your card's T&Cs, then track spend by that month.", BOLD(44), 880):
            center_text(d, yy, ln, BOLD(44), c); yy += 58
    return img

def end(img, d, t):
    lt = t - T_END
    f = BLACK(int(64 * (.85 + .15 * back(lt / .35))))
    yy = 420
    for ln in ["Send this to the friend", "who thinks their cap", "resets on the 1st"]:
        center_text(d, yy, ln, f, WHITE if ln != "resets on the 1st" else GOLD); yy += 84
    if lt > .6:
        c = mix(INK, MUTED, ease((lt - .6) / .4)); yy = 900
        disc = ("Example is illustrative: spend amounts and statement dates vary. Cap rules from Citibank Singapore and HSBC Singapore, "
                "info as of 1 Dec 2026. Check your card's T&Cs. Education, not financial advice. Not sponsored.")
        for ln in wrap(d, disc, REG(30), 880): center_text(d, yy, ln, REG(30), c); yy += 42
    return img

def frame(t):
    img, d = bg(t)
    if t < T_STORY:
        f = BLACK(int(96 * (.88 + .12 * back(t / .35))))
        center_text(d, 560, "Your miles cap", f, WHITE)
        center_text(d, 670, "didn't reset", f, WHITE)
        center_text(d, 780, "on the 1st.", f, GOLD)
        if t > .7: center_text(d, 940, "How S$1,600 of spend loses 2,160 miles", SEMI(40), mix(INK, MUTED, ease((t - .7) / .4)))
        return img
    if t < T_TWIST: return story(img, d, t)
    if t < T_RULE: return twist(img, d, t)
    if t < T_END: return rule(img, d, t)
    return end(img, d, t)

def audio(path):
    sr = 44100; n = int(sr * TOTAL); out = np.zeros(n); rng = np.random.default_rng(2)
    def put(sig, t, amp):
        i = int(t * sr); m = min(len(sig), n - i)
        if m > 0: out[i:i + m] += amp * sig[:m]
    def tone(f, dur, dec): tt = np.arange(int(sr * dur)) / sr; return np.sin(2 * np.pi * f * tt) * np.exp(-tt * dec)
    note = lambda m: 440 * 2 ** ((m - 69) / 12)
    bpm = 100; beat = 60 / bpm; prog = [[50, 53, 57], [46, 50, 53], [53, 57, 60], [48, 52, 55]]; t = 0; k = 0
    while t < TOTAL:
        ch = prog[k % 4]
        for b in range(4):
            tb = t + b * beat; kl = int(.2 * sr); kk = np.arange(kl) / sr
            put(np.sin(2 * np.pi * (48 + 70 * np.exp(-kk * 35)) * kk) * np.exp(-kk * 14), tb, .28)
            put(rng.standard_normal(int(.04 * sr)) * np.exp(-np.arange(int(.04 * sr)) / sr * 90), tb + beat / 2, .045)
            put(tone(note(ch[0] - 24), beat * .9, 3), tb, .16)
            for j, m in enumerate([ch[0] + 12, ch[2] + 12, ch[1] + 12, ch[2] + 12]):
                put(tone(note(m), beat * .5, 9), tb + j * beat / 4, .045)
        t += 4 * beat; k += 1
    out *= .5
    for ts in SPEND_AT: put(tone(note(84), .25, 18) + tone(note(91), .25, 18), ts, .25)            # coin pops
    put(tone(note(79), .5, 5) + tone(note(83), .5, 5) + tone(note(86), .5, 5), RESET_AT, .2)       # happy chime
    th = np.arange(int(.5 * sr)) / sr; put(np.sin(2 * np.pi * 60 * th) * np.exp(-th * 8) + .5 * rng.standard_normal(len(th)) * np.exp(-th * 25), SPEND_AT[3] + .5, .5)  # stamp thud
    for ts in (T_TWIST, T_RULE, T_END):
        sw = rng.standard_normal(int(.35 * sr)); put(np.convolve(sw * np.sin(np.linspace(0, np.pi, len(sw))), np.ones(30) / 30, 'same'), ts - .1, .25)
    for j, m in enumerate([67, 63, 60]): put(tone(note(m), .6, 4), T_TWIST + 3.6 + j * .12, .22)   # sad trombone-ish
    fade = int(1.5 * sr); out[-fade:] *= np.linspace(1, 0, fade); out = out / np.max(np.abs(out)) * .85
    dd = (out * 32767).astype(np.int16)
    with wave.open(path, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.column_stack([dd, dd]).ravel().tobytes())

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "cap_trap.mp4"
    if len(sys.argv) > 2:
        for i, tt in enumerate([0.1, 6.0, 9.0, 13.5, 16.0, 20.5, 24.5, 30.5]): frame(tt).save(f"/tmp/ct{i}.png")
        sys.exit()
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "/tmp/ct_v.mp4"], stdin=subprocess.PIPE)
    for i in range(int(TOTAL * FPS)): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); audio("/tmp/ct_a.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/ct_v.mp4", "-i", "/tmp/ct_a.wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
    print("done", TOTAL)
