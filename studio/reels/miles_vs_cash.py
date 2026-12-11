"""'Cashback or miles?' - 19s this-or-that race Reel. Two counters race over 12 months, then the miles get valued."""
import math, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from citi_game import (W, H, FPS, INK, CARD, LINE, GOLD, GREEN, RED, MUTED, WHITE, BLACK, BOLD, SEMI, REG,
                       ease, back, clamp, center_text, wrap, mix)

LABEL = "THIS OR THAT"
T_RACE, T_VALUE, T_EVEN, T_END, TOTAL = 1.4, 8.2, 12.6, 15.8, 19.5
BLUE = (88, 170, 240)

def bg(t):
    img = Image.new("RGB", (W, H), INK)
    g = Image.new("L", (W, H), 0); gd = ImageDraw.Draw(g)
    gx = 540 + 220 * math.sin(t * 0.8); gd.ellipse([gx - 520, 520, gx + 520, 1560], fill=38)
    g = g.filter(ImageFilter.GaussianBlur(160)); img.paste(Image.new("RGB", (W, H), (40, 110, 80)), (0, 0), g)
    d = ImageDraw.Draw(img)
    d.ellipse([90, 204, 112, 226], fill=GOLD); d.text((126, 200), "CARDS & CENTS", font=BOLD(30), fill=WHITE)
    f = BOLD(26); d.text((990 - d.textlength(LABEL, font=f), 203), LABEL, font=f, fill=MUTED)
    return img, d

def panel(d, x, title, sub, val, col, hl=0):
    d.rounded_rectangle([x, 560, x + 430, 1100], radius=40, fill=CARD, outline=mix(LINE, col, hl), width=6)
    d.text((x + 40, 600), title, font=BLACK(54), fill=col)
    for i, ln in enumerate(wrap(d, sub, SEMI(30), 360)): d.text((x + 40, 676 + i * 38), ln, font=SEMI(30), fill=MUTED)
    f = BLACK(70); tw = d.textlength(val, font=f); d.text((x + 215 - tw / 2, 900), val, font=f, fill=WHITE)

def frame(t):
    img, d = bg(t)
    if t < T_RACE:
        f = BLACK(int(100 * (.88 + .12 * back(t / .3))))
        center_text(d, 290, "S$1,500 a month.", f, WHITE)
        center_text(d, 405, "Cashback or miles?", f, GOLD)
        panel(d, 90, "CASHBACK", "1.7% flat", "S$0", GREEN)
        panel(d, 560, "MILES", "4 mpd to S$1,000, then 0.4", "0 mi", BLUE)
        center_text(d, 1170, "Pick one before the race ends 👇".replace(" 👇", ""), SEMI(40), MUTED)
        return img
    if t < T_VALUE:
        p = ease((t - T_RACE) / (T_VALUE - T_RACE - .6)); month = max(1, min(12, int(p * 12) + 1)) if p < 1 else 12
        center_text(d, 330, f"Month {month} of 12", BLACK(80), WHITE)
        d.rounded_rectangle([90, 450, 990, 480], radius=15, fill=CARD); d.rounded_rectangle([90, 450, 90 + 900 * p, 480], radius=15, fill=GOLD)
        panel(d, 90, "CASHBACK", "1.7% flat", f"S${int(25.5 * month)}", GREEN)
        panel(d, 560, "MILES", "4 mpd to S$1,000, then 0.4", f"{4200 * month:,} mi", BLUE)
        if p >= 1: center_text(d, 1170, "Which one is actually worth more?", BOLD(44), mix(INK, WHITE, ease((t - T_VALUE + .6) / .4)))
        return img
    if t < T_EVEN:
        lt = t - T_VALUE
        center_text(d, 300, "50,400 miles are worth…", BLACK(64), WHITE)
        center_text(d, 390, "depends how you redeem", SEMI(40), MUTED)
        rows = [("at 1¢ a mile", "S$504"), ("at 1.5¢ a mile", "S$756"), ("at 2¢ a mile", "S$1,008")]
        for i, (a, b) in enumerate(rows):
            k = ease((lt - .2 - i * .5) / .35); y = 500 + i * 170 + 30 * (1 - k)
            d.rounded_rectangle([90, y, 990, y + 140], radius=34, fill=mix(INK, CARD, k), outline=mix(INK, BLUE, k), width=4)
            d.text((140, y + 44), a, font=SEMI(42), fill=mix(INK, MUTED, k))
            fb = BLACK(66); d.text((950 - d.textlength(b, font=fb), y + 30), b, font=fb, fill=mix(INK, WHITE, k))
        k = ease((lt - 2.0) / .4)
        d.rounded_rectangle([90, 1040, 990, 1180], radius=34, fill=mix(INK, CARD, k), outline=mix(INK, GREEN, k), width=4)
        d.text((140, 1084), "vs cashback", font=SEMI(42), fill=mix(INK, MUTED, k))
        fb = BLACK(66); d.text((950 - d.textlength("S$306", font=fb), 1070), "S$306", font=fb, fill=mix(INK, GREEN, k))
        return img
    if t < T_END:
        lt = t - T_EVEN
        center_text(d, 330, "Miles win if each mile", BLACK(64), WHITE)
        f = BLACK(int(150 * max(.05, min(1.1, back(lt / .35))))); center_text(d, 430, "> 0.61¢", f, GOLD)
        if lt > .8:
            c = mix(INK, WHITE, ease((lt - .8) / .4)); yy = 700
            for ln in ["...but only if you actually redeem,", "pay the transfer fees,", "and keep spend in the bonus categories."]:
                center_text(d, yy, ln, SEMI(44), c); yy += 64
            center_text(d, 950, "Cashback: smaller, but certain.", BOLD(48), mix(INK, GREEN, ease((lt - 1.4) / .4)))
        return img
    lt = t - T_END
    f = BLACK(int(84 * (.88 + .12 * back(lt / .3))))
    center_text(d, 380, "Team miles", f, BLUE); center_text(d, 480, "or team cashback?", f, GREEN)
    center_text(d, 620, "Comment below", BLACK(60), WHITE)
    if lt > .5:
        c = mix(INK, MUTED, ease((lt - .5) / .4)); yy = 820
        disc = ("Illustrative maths, not any specific card. Mile values are assumptions. "
                "Education, not financial advice. Not sponsored.")
        for ln in wrap(d, disc, REG(30), 860): center_text(d, yy, ln, REG(30), c); yy += 42
    return img

def audio(path):
    sr = 44100; n = int(sr * TOTAL); out = np.zeros(n); rng = np.random.default_rng(3)
    def put(sig, t, amp):
        i = int(t * sr); m = min(len(sig), n - i)
        if m > 0: out[i:i + m] += amp * sig[:m]
    def tone(f, dur, dec): tt = np.arange(int(sr * dur)) / sr; return np.sin(2 * np.pi * f * tt) * np.exp(-tt * dec)
    note = lambda m: 440 * 2 ** ((m - 69) / 12)
    bpm = 124; beat = 60 / bpm; prog = [[57, 60, 64], [53, 57, 60], [55, 59, 62], [52, 55, 59]]; t = 0; k = 0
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
    for i in range(12): put(tone(note(84 + (i % 3) * 2), .12, 25), T_RACE + i * (T_VALUE - T_RACE - .6) / 12, .2)  # month ticks
    for i in range(4): put(tone(note(76 + i * 3), .4, 6), T_VALUE + .2 + i * .5, .2)
    put(tone(note(72), .6, 4) + tone(note(79), .6, 4) + tone(note(84), .6, 4), T_EVEN, .25)
    for ts in (T_RACE, T_VALUE, T_END):
        sw = rng.standard_normal(int(.3 * sr)); put(np.convolve(sw * np.sin(np.linspace(0, np.pi, len(sw))), np.ones(30) / 30, 'same'), ts - .1, .25)
    fade = int(1.2 * sr); out[-fade:] *= np.linspace(1, 0, fade); out = out / np.max(np.abs(out)) * .85
    dd = (out * 32767).astype(np.int16)
    with wave.open(path, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.column_stack([dd, dd]).ravel().tobytes())

if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        for i, tt in enumerate([0.05, 3.0, 7.9, 10.8, 13.8, 17.5]): frame(tt).save(f"/tmp/mv{i}.png")
        sys.exit()
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "/tmp/mv_v.mp4"], stdin=subprocess.PIPE)
    for i in range(int(TOTAL * FPS)): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); audio("/tmp/mv_a.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/mv_v.mp4", "-i", "/tmp/mv_a.wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
    print("done")
