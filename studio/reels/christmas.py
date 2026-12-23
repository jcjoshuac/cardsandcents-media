"""'Pick a present' Christmas Reel (25 Dec 2026). Usage: python3 christmas.py <out> [stills]
Pick-a-letter game: 4 presents, each hides a money habit for 2027. Bells: Jingle Bells (1857, public domain), own synth."""
import math, random, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from citi_game import W, H, FPS, INK, CARD, LINE, GOLD, GREEN, RED, MUTED, WHITE, BLACK, BOLD, SEMI, ease, back, center_text, wrap, mix
from week52 import fade, para, timer, disclaimer, pop

CREAM = (250, 241, 222)
G = [("A", (206, 62, 58), GOLD, "Pay every card bill in full", "On time, every month."),
     ("B", (38, 140, 92), CREAM, "Save first, spend later", "Auto-transfer to savings on payday."),
     ("C", (226, 164, 52), (176, 44, 44), "Wait 24 hours before big buys", "Still want it tomorrow? Then decide."),
     ("D", (236, 226, 206), (190, 50, 48), "Cancel one subscription", "The one you forgot you're paying for.")]
PICK, OPEN, EACH = 2.2, 5.4, 2.3
CTA = OPEN + 4 * EACH; TOTAL = CTA + 4.6
R = Image.BICUBIC

BREAK = [("Pay every card", "bill in full"), ("Save first,", "spend later"), ("Wait 24 hours", "before big buys"), ("Cancel one", "subscription")]

def sprite(col, rib, letter, s=400):
    """body and lid drawn at 2x then reduced, so edges are smooth"""
    z = s * 2
    b = Image.new("RGBA", (z, z)); d = ImageDraw.Draw(b)
    dark = mix(col, (0, 0, 0), .18)
    d.rounded_rectangle([z*.12, z*.36, z*.88, z*.96], radius=z*.03, fill=col)
    d.rectangle([z*.12, z*.36, z*.88, z*.41], fill=dark)
    d.rectangle([z*.44, z*.36, z*.56, z*.96], fill=rib)
    d.ellipse([z*.35, z*.51, z*.65, z*.81], fill=INK)
    f = BLACK(int(z*.21)); w = d.textlength(letter, font=f); d.text((z*.5 - w/2, z*.532), letter, font=f, fill=WHITE)
    l = Image.new("RGBA", (z, z)); d = ImageDraw.Draw(l)
    for sx in (-1, 1):
        d.polygon([(z*.5, z*.24), (z*(.5 + sx*.24), z*.06), (z*(.5 + sx*.27), z*.2)], fill=rib)
        d.ellipse([z*(.5 + sx*.18) - z*.1, z*.05, z*(.5 + sx*.18) + z*.1, z*.21], fill=rib)
        d.ellipse([z*(.5 + sx*.18) - z*.045, z*.095, z*(.5 + sx*.18) + z*.045, z*.165], fill=mix(rib, (0, 0, 0), .3))
    d.rounded_rectangle([z*.08, z*.23, z*.92, z*.37], radius=z*.025, fill=mix(col, WHITE, .1))
    d.rectangle([z*.44, z*.23, z*.56, z*.37], fill=rib)
    d.ellipse([z*.445, z*.1, z*.555, z*.21], fill=mix(rib, (0, 0, 0), .15))
    return b.resize((s, s), Image.LANCZOS), l.resize((s, s), Image.LANCZOS)
SPR = [sprite(c, r, L) for L, c, r, *_ in G]
WHOLE = [Image.alpha_composite(b, l) for b, l in SPR]

def put(img, spr, cx, cy, size, rot=0):
    s = spr.resize((int(size), int(size)), R)
    if rot: s = s.rotate(rot, resample=R)
    img.paste(s, (int(cx - s.width/2), int(cy - s.height/2)), s)

def base():
    g = Image.new("L", (W//4, H//4), 0); ImageDraw.Draw(g).ellipse([5, 130, 265, 390], fill=48)
    g = g.filter(ImageFilter.GaussianBlur(40)).resize((W, H))
    b = Image.new("RGB", (W, H), INK); b.paste(Image.new("RGB", (W, H), (40, 110, 80)), (0, 0), g); return b
BASE = base(); rnd = random.Random(4)
SNOW = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(3, 8), rnd.uniform(60, 150), rnd.uniform(0, 6)) for _ in range(70)]
LIGHTS = [(230, 90, 80), GOLD, (90, 200, 140), (120, 180, 240)]

def scene(t):
    img = BASE.copy(); d = ImageDraw.Draw(img)
    for x, y, r, v, p in SNOW:
        yy = (y + v*t) % (H + 20) - 10; xx = x + 18*math.sin(t*.9 + p); c = mix(INK, WHITE, .22 + r/22)
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=c)
    wire = [(x, 150 + 45*math.sin(math.pi*((x % 360)/360))) for x in range(0, W + 1, 12)]
    d.line(wire, fill=(60, 95, 82), width=5)
    for i in range(12):
        x = 45 + i*90; y = 150 + 45*math.sin(math.pi*((x % 360)/360)); on = (i + int(t*105/60)) % 2
        c = LIGHTS[i % 4]; c = c if on else mix(INK, c, .45)
        d.ellipse([x - 15, y + 4, x + 15, y + 44], fill=c)
    return img, d

POS = [(310, 830), (770, 830), (310, 1260), (770, 1260)]
def frame(t):
    img, d = scene(t)
    if t < OPEN:
        if t < PICK:
            center_text(d, 285, "Pick a present.", BLACK(int(112*pop(t, 0) if t > .02 else 106)), WHITE)
            center_text(d, 425, "It's your money habit for 2027", BOLD(50), GOLD)
        else:
            center_text(d, 285, "Lock in your letter", BLACK(int(92*pop(t, PICK))), GOLD)
            center_text(d, 410, "A, B, C or D?", BOLD(54), WHITE)
        for i, (x, y) in enumerate(POS):
            beat = max(0, math.sin(t*math.pi*105/60 - i*math.pi/2))
            put(img, WHOLE[i], x, y - 16*beat, 390, 4*math.sin(t*5 + i*1.6))
        if t > PICK:
            d = ImageDraw.Draw(img); d.ellipse([418, 938, 662, 1182], fill=INK); timer(d, min(2.99, t - PICK), 960, 3.2)
        return img
    if t < CTA:
        i = int((t - OPEN)//EACH); lt = t - OPEN - i*EACH; L, col, rib, head, sub = G[i]
        acc = col if L != "D" else CREAM
        k = ease((lt - .3)/.4)
        shake = 6*math.sin(lt*45) if lt < .3 else 0
        if 0 < k and lt < 1.0:   # burst behind the box
            for a in range(14):
                an = a/14*2*math.pi + .1; r0, r1 = 150 + 180*k, 150 + 330*k
                d.line([(540 + r0*math.cos(an), 1180 + r0*math.sin(an)), (540 + r1*math.cos(an), 1180 + r1*math.sin(an))], fill=mix(GOLD, (24, 60, 47), min(1, lt)), width=12)
        put(img, SPR[i][0], 540, 1200, 560*(.85 + .15*back(lt/.3)) if i or lt > .05 else 520, shake)
        put(img, SPR[i][1], 540 + 255*k, 1200 - 170*math.sin(math.pi*min(1, k)*.75) + 120*k*k, 560, shake - 38*k)
        d = ImageDraw.Draw(img)
        if k > 0:
            s = .6 + .4*back((lt - .3)/.4); cy = 1000 - 390*k; hw, hh = 450*s, 235*s
            d.rounded_rectangle([540 - hw, cy - hh, 540 + hw, cy + hh], radius=44, fill=CARD, outline=acc, width=8)
            if s > .93:
                ls = BREAK[i]; y = cy - (len(ls)*90 + 70)/2
                for ln in ls: center_text(d, y, ln, BLACK(76), WHITE); y += 90
                center_text(d, y + 18, sub, SEMI(42), GOLD)
        for j in range(4):
            c = GOLD if j <= i else LINE; x = 450 + j*60; d.ellipse([x - 11, 279, x + 11, 301], fill=c)
        return img
    center_text(d, 290, "Which one did you get?", BLACK(int(78*pop(t, CTA))), WHITE)
    center_text(d, 395, "Comment A, B, C or D", BLACK(68), GOLD)
    for i, (L, col, rib, head, sub) in enumerate(G):
        k = ease((t - CTA - .2 - i*.15)/.35)
        if k <= 0: continue
        y = 530 + i*135; x = 90 - 60*(1 - k)
        d.rounded_rectangle([x, y, x + 900, y + 115], radius=28, fill=mix(INK, CARD, k), outline=mix(INK, LINE, k), width=4)
        put(img, WHOLE[i], x + 72, y + 54, 104)
        d.text((x + 145, y + 32), head, font=BOLD(42), fill=mix(INK, WHITE, k))
    fade(d, t, CTA + 1.0, 1100, "Send this to a friend and let them pick", SEMI(42), WHITE)
    fade(d, t, CTA + 1.3, 1190, "Merry Christmas!", BLACK(72), GOLD)
    disclaimer(d, t, CTA + 1.5, 1310, "General money habits, not tailored to you. Education, not financial advice. Not sponsored.")
    return img

def audio(path):
    sr = 44100; n = int(sr*TOTAL); out = np.zeros(n); rng = np.random.default_rng(3)
    def put_(sig, t, a):
        i = int(t*sr); m = min(len(sig), n - i)
        if m > 0 and i >= 0: out[i:i + m] += a*sig[:m]
    hz = lambda m: 440*2**((m - 69)/12)
    def bell(m, dur=1.1):
        tt = np.arange(int(sr*dur))/sr
        return sum(a*np.sin(2*np.pi*hz(m)*r*tt)*np.exp(-tt*k) for r, a, k in [(1, 1, 3.5), (2, .5, 5), (3.01, .25, 8), (4.2, .12, 12)])
    def shaker(): 
        m = int(.07*sr); x = rng.standard_normal(m); return np.diff(x, prepend=0)*np.exp(-np.arange(m)/sr*55)
    beat = 60/105
    E, F, Gg, C, D = 76, 77, 79, 72, 74
    mel = [(E,1),(E,1),(E,2),(E,1),(E,1),(E,2),(E,1),(Gg,1),(C,1.5),(D,.5),(E,4),(F,1),(F,1),(F,1.5),(F,.5),(F,1),(E,1),(E,1),(E,.5),(E,.5),(Gg,1),(Gg,1),(F,1),(D,1),(C,4)]
    t = 0
    for m, l in mel: put_(bell(m), t*beat, .17); put_(bell(m - 12), t*beat, .05); t += l
    ch = [48, 48, 48, 48, 53, 48, 55, 48]
    b = 0
    while b*beat < TOTAL:
        c = ch[int(b//4) % 8]; tt = np.arange(int(sr*beat*.9))/sr
        put_(np.sin(2*np.pi*hz(c - 12 + (7 if b % 2 else 0))*tt)*np.exp(-tt*4), b*beat, .22)
        if b % 2: 
            for q in (4, 7): put_(bell(c + 12 + q, .3), b*beat, .04)
        put_(shaker(), b*beat, .09); put_(shaker(), (b + .5)*beat, .05); b += 1
    for s in range(3): put_(bell(96, .15), PICK + s, .12)
    for i in range(4):
        ts = OPEN + i*EACH + .3; m = int(.3*sr); w = rng.standard_normal(m)*np.sin(np.linspace(0, np.pi, m)); put_(np.convolve(w, np.ones(25)/25, 'same'), ts - .1, .35)
        for j, k in enumerate([84, 88, 91, 96]): put_(bell(k, .5), ts + .05 + j*.05, .08)
    f = int(.9*sr); out[-f:] *= np.linspace(1, 0, f); out = out/np.max(np.abs(out))*.85; q = (out*32767).astype(np.int16)
    with wave.open(path, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.column_stack([q, q]).tobytes())

if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        ts = [0, 3.5, OPEN + .45, OPEN + 1.5, OPEN + EACH + 1.5, OPEN + 2*EACH + 1.5, OPEN + 3*EACH + 1.5, TOTAL - .5]
        sh = Image.new("RGB", (4*405, 2*720))
        for i, tt in enumerate(ts): sh.paste(frame(tt).resize((405, 720)), ((i % 4)*405, i//4*720))
        sh.save(out); sys.exit()
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "/tmp/xm_v.mp4"], stdin=subprocess.PIPE)
    for i in range(int(TOTAL*FPS)): p.stdin.write(frame(i/FPS).tobytes())
    p.stdin.close(); p.wait(); audio("/tmp/xm_a.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/xm_v.mp4", "-i", "/tmp/xm_a.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], check=True)
    print("done", TOTAL)
