"""'SGD or YEN?' - 19s game Reel on dynamic currency conversion. Terminal illustration, countdown, reveal, cost race."""
import math, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from citi_game import (W, H, FPS, INK, CARD, LINE, GOLD, GREEN, RED, MUTED, WHITE, BLACK, BOLD, SEMI, REG,
                       ease, back, clamp, center_text, wrap, mix)

LABEL = "TRAVEL TRAP"
T_COUNT, T_REVEAL, T_WHY, T_RULE, T_END, TOTAL = 1.6, 4.6, 6.4, 13.4, 16.0, 19.5

def bg(t):
    img = Image.new("RGB", (W, H), INK)
    g = Image.new("L", (W // 4, H // 4), 0); gd = ImageDraw.Draw(g)
    gx = 135 + 55 * math.sin(t * 0.8); gd.ellipse([gx - 130, 130, gx + 130, 390], fill=38)
    g = g.filter(ImageFilter.GaussianBlur(40)).resize((W, H)); img.paste(Image.new("RGB", (W, H), (40, 110, 80)), (0, 0), g)
    d = ImageDraw.Draw(img)
    d.ellipse([90, 204, 112, 226], fill=GOLD); d.text((126, 200), "CARDS & CENTS", font=BOLD(30), fill=WHITE)
    f = BOLD(26); d.text((990 - d.textlength(LABEL, font=f), 203), LABEL, font=f, fill=MUTED)
    return img, d

def terminal(d, cy, sel=None, pulse=0):
    # generic card terminal illustration (no brands)
    x0, x1 = 290, 790
    d.rounded_rectangle([x0, cy, x1, cy + 620], radius=60, fill=(28, 36, 34), outline=(70, 90, 82), width=6)
    d.rounded_rectangle([x0 + 40, cy + 40, x1 - 40, cy + 330], radius=24, fill=(214, 232, 224))
    d.text((x0 + 80, cy + 70), "PAY IN", font=BOLD(34), fill=(40, 60, 52))
    for i, lab in enumerate(["SGD", "JPY"]):
        bx = x0 + 70 + i * 200; by = cy + 140
        if sel == lab: fill, out, tc = (GREEN if lab == "JPY" else RED), (GREEN if lab == "JPY" else RED), WHITE
        elif sel: fill, out, tc = (190, 205, 198), (170, 185, 178), (130, 145, 138)
        else: fill, out, tc = WHITE, mix((120, 140, 132), GOLD, pulse), (20, 40, 32)
        d.rounded_rectangle([bx, by, bx + 160, by + 130], radius=22, fill=fill, outline=out, width=6)
        f = BLACK(52); w = d.textlength(lab, font=f); d.text((bx + 80 - w / 2, by + 30), lab, font=f, fill=tc)
    for r in range(3):
        for c in range(3):
            kx = x0 + 95 + c * 110; ky = cy + 370 + r * 75
            d.rounded_rectangle([kx, ky, kx + 90, ky + 55], radius=14, fill=(52, 64, 60))

def frame(t):
    img, d = bg(t)
    pulse = .5 + .5 * math.sin(t * 9)
    if t < T_COUNT:
        f = BLACK(int(86 * (.9 + .1 * back(t / .3))))
        center_text(d, 290, "The terminal asks:", f, WHITE)
        center_text(d, 395, "SGD or YEN?", f, GOLD)
        terminal(d, 560, None, pulse)
        center_text(d, 1220, "One of these costs you more.", BOLD(46), WHITE)
        return img
    if t < T_REVEAL:
        lt = t - T_COUNT; n = 3 - int(lt)
        center_text(d, 290, "Pick one before 0", BLACK(80), WHITE)
        terminal(d, 470, None, pulse)
        pop = 1 + .3 * max(0, 1 - (lt % 1.0) / .25)
        d.ellipse([440, 1130, 640, 1330], outline=LINE, width=14)
        d.arc([440, 1130, 640, 1330], -90, -90 + 360 * (1 - lt / 3), fill=GOLD if n > 1 else RED, width=14)
        f = BLACK(int(96 * pop)); center_text(d, 1230 - 58 * pop, str(max(1, n)), f, WHITE)
        return img
    if t < T_WHY:
        lt = t - T_REVEAL
        f = BLACK(int(100 * max(.05, min(1.1, back(lt / .3)))))
        center_text(d, 290, "Pick YEN.", f, GREEN)
        terminal(d, 470, "JPY")
        if lt > .5: center_text(d, 1160, "Paying in SGD lets the shop", BOLD(46), mix(INK, WHITE, ease((lt - .5) / .3)))
        if lt > .7: center_text(d, 1222, "set its own exchange rate.", BOLD(46), mix(INK, WHITE, ease((lt - .7) / .3)))
        return img
    if t < T_RULE:
        lt = t - T_WHY
        center_text(d, 290, "S$1,000 of shopping in Japan", BLACK(60), WHITE)
        center_text(d, 370, "illustrative example", SEMI(36), MUTED)
        rows = [("Pay in YEN", "your card's FX fee, up to 3.25%*", 32.5, GREEN),
                ("Pay in SGD", "shop's markup (6% assumed)", 60.0, RED),
                ("", "+ your bank's DCC fee, 2.8%*", 29.7, RED)]
        y = 480
        for i, (a, b, v, col) in enumerate(rows):
            k = ease((lt - .3 - i * 1.0) / .5)
            if k <= 0: y += 190; continue
            if a: d.text((90, y), a, font=BLACK(52), fill=mix(INK, col, k))
            d.text((90, y + 62), b, font=SEMI(36), fill=mix(INK, MUTED, k))
            bw = 900 * v / 100 * min(1, ease((lt - .5 - i * 1.0) / .7))
            d.rounded_rectangle([90, y + 112, 90 + max(30, bw), y + 160], radius=24, fill=mix(INK, col, k))
            s = f"S${v:,.2f}".replace(".00", "").replace(".50", ".50"); d.text((110 + max(30, bw), y + 112), s, font=BOLD(40), fill=mix(INK, WHITE, k))
            y += 190
        if lt > 3.6:
            k = ease((lt - 3.6) / .4)
            d.rounded_rectangle([90, 1080, 990, 1300], radius=36, fill=mix(INK, CARD, k), outline=mix(INK, GOLD, k), width=5)
            center_text(d, 1105, "About S$33 vs about S$90", BLACK(58), mix(INK, WHITE, k))
            center_text(d, 1190, "on the same shopping trip", SEMI(40), mix(INK, MUTED, k))
        if lt > 4.6:
            center_text(d, 1350, "*DBS card fees. Other banks' fees vary.", REG(28), mix(INK, MUTED, ease((lt - 4.6) / .4)))
        return img
    if t < T_END:
        lt = t - T_RULE
        f = BLACK(int(92 * (.88 + .12 * back(lt / .3))))
        center_text(d, 380, "Overseas, always", f, WHITE)
        center_text(d, 490, "pay in the", f, WHITE)
        center_text(d, 600, "local currency.", f, GOLD)
        if lt > .6: center_text(d, 780, "Same at overseas websites with an SGD option.", SEMI(38), mix(INK, MUTED, ease((lt - .6) / .4)))
        return img
    lt = t - T_END
    f = BLACK(int(72 * (.88 + .12 * back(lt / .3))))
    center_text(d, 380, "Send this to the friend", f, WHITE)
    center_text(d, 470, "you're travelling with", f, GOLD)
    if lt > .5:
        c = mix(INK, MUTED, ease((lt - .5) / .4)); yy = 680
        disc = ("Illustrative maths; shop markups vary. Fees from DBS Singapore's card fee page, info as of 16 Dec 2026. "
                "Check your bank's T&Cs. Education, not financial advice. Not sponsored.")
        for ln in wrap(d, disc, REG(30), 860): center_text(d, yy, ln, REG(30), c); yy += 42
    return img

def audio(path):
    sr = 44100; n = int(sr * TOTAL); out = np.zeros(n); rng = np.random.default_rng(5)
    def put(sig, t, amp):
        i = int(t * sr); m = min(len(sig), n - i)
        if m > 0: out[i:i + m] += amp * sig[:m]
    def tone(f, dur, dec): tt = np.arange(int(sr * dur)) / sr; return np.sin(2 * np.pi * f * tt) * np.exp(-tt * dec)
    note = lambda m: 440 * 2 ** ((m - 69) / 12)
    bpm = 120; beat = 60 / bpm; prog = [[57, 60, 64], [53, 57, 60], [55, 59, 62], [52, 55, 59]]; t = 0; k = 0
    while t < TOTAL:
        ch = prog[k % 4]
        for b in range(4):
            tb = t + b * beat; kl = int(.2 * sr); kk = np.arange(kl) / sr
            put(np.sin(2 * np.pi * (50 + 70 * np.exp(-kk * 35)) * kk) * np.exp(-kk * 14), tb, .3)
            put(rng.standard_normal(int(.04 * sr)) * np.exp(-np.arange(int(.04 * sr)) / sr * 90), tb + beat / 2, .05)
            put(tone(note(ch[0] - 24), beat * .9, 3), tb, .16)
            for j, m in enumerate([ch[0] + 12, ch[2] + 12, ch[1] + 12, ch[2] + 12]): put(tone(note(m), beat * .5, 9), tb + j * beat / 4, .045)
        t += 4 * beat; k += 1
    out *= .5
    for s in (0, 1, 2): put(tone(1800 if s < 2 else 2200, .06, 60), T_COUNT + s, .35)
    put(tone(note(76), .6, 5) + tone(note(79), .6, 5) + tone(note(84), .6, 4), T_REVEAL, .25)
    for i in range(3): put(tone(note(72 - i * 4), .3, 8), T_WHY + .5 + i * 1.0, .2)
    for ts in (T_WHY, T_RULE, T_END):
        sw = rng.standard_normal(int(.3 * sr)); put(np.convolve(sw * np.sin(np.linspace(0, np.pi, len(sw))), np.ones(30) / 30, 'same'), ts - .1, .25)
    fade = int(1.2 * sr); out[-fade:] *= np.linspace(1, 0, fade); out = out / np.max(np.abs(out)) * .85
    dd = (out * 32767).astype(np.int16)
    with wave.open(path, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.column_stack([dd, dd]).ravel().tobytes())

if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        for i, tt in enumerate([0.05, 2.5, 5.5, 11.5, 14.5, 18.0]): frame(tt).save(f"/tmp/dc{i}.png")
        sys.exit()
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "/tmp/dc_v.mp4"], stdin=subprocess.PIPE)
    for i in range(int(TOTAL * FPS)): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); audio("/tmp/dc_a.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/dc_v.mp4", "-i", "/tmp/dc_a.wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
    print("done")
