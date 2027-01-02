"""Money Memo Reel maker: animated scenes + narration + word-by-word captions + soft music.
Usage: python3 memo/reel.py reel.json outdir [--stills]
Writes outdir/reel.mp4 (1080x1920, 30fps) and outdir/check.png (one frame per scene, plus the cover). --stills makes check.png only.
Exits non-zero with NOT OK if any text overflows or the length is outside 20-70s.

Setup, once per session:
  pip install kokoro-onnx soundfile playwright numpy
  Voice files go in ~/.memo-voice/ and are downloaded automatically from the kokoro-onnx GitHub release.

reel.json:
{"tab":"Rates|Dates|Save|Deals|Markets",
 "scenes":[
  {"type":"versus","head":"Same bank. Same S$100,000.","left":["Mei","S$100,000","SGD"],"right":["Jay","S$0","USD"],"winner":"left","say":["Sentence one.","Sentence two."]},
  {"type":"big","head":"Insured up to","big":"S$100,000","sub":"per person, per bank","say":[...]},
  {"type":"rows","head":"What's insured","rows":[["SGD savings","Yes"],["USD deposit","No"]],"say":[...]},
  {"type":"end","head":"Check yours today","items":["Add up each bank","Spot foreign currency"],"source":"Sources: ... Read 3 Jan 2027. Education, not financial advice. Not sponsored.","say":[...]}]}
"say" is what the narrator speaks and what the captions show. Write numbers as you want them read on screen ("S$100,000"); say_as() turns them into speech.
The first scene is the cover: it must show the whole hook, with nothing missing, from frame 1.
"""
import sys, json, html, os, re, subprocess, wave, urllib.request
import numpy as np
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); VO = "am_fenrir"; SPEED = 1.08; SR = 24000; FPS = 30
TABS = {"Rates": ("#FFD60A", "#111", "#fff"), "Dates": ("#FF7A3D", "#111", "#fff"), "Save": ("#3DDC84", "#111", "#fff"), "Deals": ("#FF9EC7", "#111", "#fff"), "Markets": ("#1F45E0", "#fff", "#111")}
e = lambda s: html.escape(str(s).replace("'", "\u2019"))

def words(n):
    n = int(n); o = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split(); t = "x x twenty thirty forty fifty sixty seventy eighty ninety".split()
    if n < 20: return o[n]
    if n < 100: return t[n//10] + ("" if n % 10 == 0 else "-" + o[n % 10])
    if n < 1000: return o[n//100] + " hundred" + ("" if n % 100 == 0 else " and " + words(n % 100))
    for v, w in ((10**9, "billion"), (10**6, "million"), (1000, "thousand")):
        if n >= v: return words(n//v) + " " + w + ("" if n % v == 0 else " " + words(n % v))

def say_as(s):
    def money(m):
        d, c = m[2].replace(",", ""), m[3]; u = "US dollars" if m[1] in ("US$", "USD ") else "dollars"
        if c: return f"{words(d)} {u.replace('dollars','dollars') if d!='1' else u[:-1]}" + ("" if int(c) == 0 else f" and {words(c)} cents") if d != "0" else f"{words(c)} cents"
        return f"{words(d)} {u if d != '1' else u[:-1]}"
    s = re.sub(r"(US\$|S\$|\$)([\d,]*\d)(?:\.(\d\d))?", money, s)
    s = re.sub(r"(\d+)\.(\d+)%", lambda m: f"{words(m[1])} point {' '.join(words(x) for x in m[2])} percent", s)
    s = re.sub(r"(\d+)%", lambda m: words(m[1]) + " percent", s)
    for a, b in (("SDIC", "S D I C"), ("CPF", "C P F"), ("SGD", "Singapore dollars"), ("USD", "US dollars"), ("MAS", "M A S"), ("OCBC", "O C B C"), ("UOB", "U O B"), ("DBS", "D B S"), ("HSBC", "H S B C"), ("SSB", "S S B"), ("T-bill", "tee bill"), ("HDB", "H D B"), ("MRT", "M R T")): s = s.replace(a, b)
    return s

def narrate(scenes):
    from kokoro_onnx import Kokoro
    d = os.path.expanduser("~/.memo-voice"); os.makedirs(d, exist_ok=True)
    for f in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
        if not os.path.exists(f"{d}/{f}"): urllib.request.urlretrieve(f"https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/{f}", f"{d}/{f}")
    k = Kokoro(f"{d}/kokoro-v1.0.onnx", f"{d}/voices-v1.0.bin"); audio = [np.zeros(int(.15*SR))]; t = .15; caps = []
    for s in scenes:
        s["t0"] = 0 if s is scenes[0] else t; s["beats"] = []
        for line in s["say"]:
            x, sr = k.create(say_as(line), voice=VO, speed=SPEED, lang="en-us"); assert sr == SR
            idx = np.where(np.abs(x) > .01)[0]; x = x[max(0, idx[0]-600):idx[-1]+1200]; dur = len(x)/SR; s["beats"].append(t)
            w = line.split(); wt = np.array([len(re.sub(r"[^A-Za-z]", "", say_as(q))) + 2 + (3 if q[-1] in ",.?!:" else 0) for q in w], float); c = np.concatenate([[0], np.cumsum(wt)/wt.sum()])*dur + t
            g = [];
            for i, q in enumerate(w):
                g.append(i)
                if len(" ".join(w[j] for j in g)) >= 15 or q[-1] in ".?!," or i == len(w)-1:
                    for j in g: caps.append({"a": float(c[j]), "b": float(c[j+1]), "w": [w[z] for z in g], "i": g.index(j)})
                    g = []
            gap = np.zeros(int(.16*SR)); audio += [x, gap]; t += dur + .16
        audio.append(np.zeros(int(.12*SR))); t += .12; s["t1"] = t
    scenes[-1]["t1"] = t + .9; audio.append(np.zeros(int(.9*SR)))
    return np.concatenate(audio), caps, t + .9

def music(n):
    out = np.zeros(n); beat = 60/96; bar = 4*beat; ch = [[45, 52, 57, 60], [41, 48, 53, 57], [48, 55, 60, 64], [43, 50, 55, 59]]; rng = np.random.default_rng(1)
    def add(f, s, d, a, pl):
        i = int(s*SR); m = min(int(d*SR), n-i)
        if m <= 0: return
        tt = np.arange(m)/SR; out[i:i+m] += a*(np.sin(2*np.pi*f*tt)*np.exp(-tt*5) if pl else np.sin(2*np.pi*f*tt)*np.minimum(1, tt/.4)*np.minimum(1, (m/SR-tt)/.4))
    s = 0; k = 0
    while s < n/SR:
        c = ch[k % 4]; f = lambda m: 440*2**((m-69)/12)
        for m in c: add(f(m), s, bar, .05, 0)
        for j, m in enumerate([c[1], c[2], c[3], c[2]]*2): add(f(m+12), s+j*beat/2, .5, .07, 1)
        for j in range(4):
            i = int((s+j*beat)*SR); m = min(int(.2*SR), n-i)
            if m > 0: tt = np.arange(m)/SR; out[i:i+m] += .25*np.sin(2*np.pi*(50+60*np.exp(-tt*30))*tt)*np.exp(-tt*14)
        s += bar; k += 1
    return out/np.abs(out).max()

CSS = """@font-face{font-family:Archivo;src:url('file://HERE/fonts/Archivo.ttf');font-weight:100 900;font-stretch:62% 125%}
*{box-sizing:border-box;margin:0}body{width:1080px;height:1920px;background:BG;color:FG;font-family:Archivo;overflow:hidden}
.sc{position:absolute;left:72px;right:72px;top:250px;height:1010px;display:none;flex-direction:column;justify-content:center;gap:44px}
h1{font-size:96px;font-weight:800;line-height:1.02;text-wrap:balance}.big{font-weight:900;font-stretch:62%;line-height:.86;letter-spacing:-6px;white-space:nowrap;width:max-content}
.sub{font-size:58px;font-weight:600;line-height:1.18;text-wrap:balance}.vs{display:grid;grid-template-columns:1fr 1fr;gap:28px}
.p{background:FG;color:BG;padding:34px 30px;display:flex;flex-direction:column;gap:14px;height:560px;justify-content:flex-end;position:relative;overflow:hidden}
.p .bar{position:absolute;left:0;right:0;bottom:0;background:BG;opacity:.22}.p *{position:relative}.p .bar{position:absolute}.p .n{font-size:54px;font-weight:700;position:absolute;top:30px;left:30px}.p .v{font-weight:900;font-stretch:62%;line-height:.9;white-space:nowrap;width:max-content;letter-spacing:-3px}.p .k{font-size:44px;font-weight:600;line-height:1.1}
.row{display:flex;justify-content:space-between;align-items:baseline;border-top:5px solid FG;padding:28px 0;font-size:62px;font-weight:600}.row b{font-weight:900}
.it{display:flex;gap:28px;align-items:baseline;font-size:62px;font-weight:700;line-height:1.12;border-top:5px solid FG;padding-top:28px}.it i{font-style:normal;font-weight:900}
.src{font-size:34px;font-weight:600;line-height:1.3}#cap{position:absolute;left:72px;right:130px;top:1310px;height:190px;display:flex;flex-wrap:wrap;gap:0 18px;align-content:center;font-size:74px;font-weight:900;line-height:1.15}
#cap span{padding:2px 12px;margin:0 -12px}#cap .on{background:FG;color:BG}"""

def scene_html(s):
    h = f'<h1>{e(s["head"])}</h1>'; t = s["type"]
    if t == "versus":
        p = lambda d, side: f'<div class="p"><div class="bar" data-full="{100 if s.get("winner")==side else d[3] if len(d)>3 else 0}"></div><div class="n">{e(d[0])}</div><div class="v fit" data-max="390">{e(d[1])}</div><div class="k">{e(d[2])}</div></div>'
        return h + f'<div class="vs">{p(s["left"],"left")}{p(s["right"],"right")}</div>'
    if t == "big": return h + f'<div class="big fit" data-max="936">{e(s["big"])}</div><div class="sub">{e(s.get("sub",""))}</div>'
    if t == "rows": return h + "<div>" + "".join(f'<div class="row st"><span>{e(a)}</span><b>{e(b)}</b></div>' for a, b in s["rows"]) + "</div>"
    if t == "end": return h + "".join(f'<div class="it st"><i>{i}</i><span>{e(x)}</span></div>' for i, x in enumerate(s["items"], 1)) + f'<div class="src">{e(s["source"])}</div>'
    raise SystemExit(f"unknown scene {t}")

JS = """window.S=SCENES;window.C=CAPS;const sc=[...document.querySelectorAll('.sc')],cap=document.getElementById('cap');
document.querySelectorAll('.sc').forEach(x=>x.style.display='flex');document.querySelectorAll('.fit').forEach(q=>{let z=q.classList.contains('big')?440:190;const m=+q.dataset.max;q.style.fontSize=z+'px';while(q.getBoundingClientRect().width>m&&z>50){z-=4;q.style.fontSize=z+'px'}});
window.bad=[];sc.forEach((x,i)=>{const b=x.getBoundingClientRect();[...x.querySelectorAll('*')].forEach(q=>{const r=q.getBoundingClientRect();if(!q.classList.contains('bar')&&(r.right>1012||r.bottom>b.bottom+4||r.top<b.top-4))bad.push('scene '+(i+1)+': does not fit: '+q.textContent.slice(0,40))})});
const ez=x=>{x=Math.min(1,Math.max(0,x));return 1-Math.pow(1-x,3)};let last='';
window.draw=t=>{let k=S.findIndex(s=>t<s.t1);if(k<0)k=S.length-1;const s=S[k],u=t-s.t0;
 sc.forEach((x,i)=>x.style.display=i==k?'flex':'none');const x=sc[k];
 if(k>0){const a=ez(u/.28);x.style.transform=`translateX(${(1-a)*160}px)`;x.style.opacity=a}
 const g=x.querySelector('.big');if(g&&k>0)g.style.transform=`scale(${.86+.14*ez((u-.1)/.35)})`,g.style.transformOrigin='left center';
 const st=x.querySelectorAll('.st');st.forEach((q,i)=>{const at=(s.beats[Math.min(i,s.beats.length-1)]-s.t0)*(st.length>s.beats.length?(i/st.length)*((s.t1-s.t0)*.7)/(s.beats[Math.min(i,s.beats.length-1)]-s.t0||1):1);const a=k==0?1:ez((u-Math.max(.1*i,at))/.25);q.style.opacity=a;q.style.transform=`translateY(${(1-a)*30}px)`});
 x.querySelectorAll('.bar').forEach(q=>{const f=+q.dataset.full;q.style.height=(k==0?f*(.6+.4*ez(u/1.2)):f*ez((u-.2)/.8))+'%'});
 document.body.style.setProperty('--z',t);
 let c=C.filter(c=>c.a<=t).pop();if(!c)c=C[0];const key=c.w.join(' ')+c.i;if(key!=last){last=key;cap.innerHTML='';c.w.forEach((w,i)=>{const q=document.createElement('span');q.textContent=w.replace(/'/g,'\\u2019');if(i==c.i)q.className='on';cap.append(q)})}}"""

def main(src, out, stills=False):
    d = json.load(open(src)); bg, fg, _ = TABS[d["tab"]]; os.makedirs(out, exist_ok=True); S = d["scenes"]
    v, caps, T = narrate(S); print(f"length {T:.1f}s")
    for s in S: print(f'  {s["t0"]:.1f}-{s["t1"]:.1f} {s["type"]}: {s["head"]}')
    css = CSS.replace("HERE", HERE).replace("BG", bg).replace("FG", fg)
    js = JS.replace("SCENES", json.dumps([{k: s[k] for k in ("t0", "t1", "beats")} for s in S])).replace("CAPS", json.dumps(caps))
    f = os.path.abspath(out + "/_r.html"); open(f, "w").write(f'<meta charset="utf-8"><style>{css}</style><body>' + "".join(f'<div class="sc">{scene_html(s)}</div>' for s in S) + f'<div id="cap"></div></body>')
    v = v/np.abs(v).max()*.9; n = int(T*SR); v = np.pad(v, (0, max(0, n-len(v))))[:n]; m = music(n); m[-SR:] *= np.linspace(1, 0, SR); a = np.clip(v + .07*m, -1, 1)
    with wave.open(out + "/_a.wav", "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype(np.int16).tobytes())
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920}); pg.goto("file://" + f)
        pg.evaluate("Promise.all(['900 90px Archivo','600 60px Archivo','800 90px Archivo'].map(x=>document.fonts.load(x)))"); pg.evaluate(js); bad = pg.evaluate("bad")
        if not 20 <= T <= 70: bad.append(f"length {T:.0f}s is outside 20-70s")
        ts = [0.0] + [s["t1"]-.25 for s in S]
        for i, t in enumerate(ts): pg.evaluate("t=>draw(t)", t); pg.screenshot(path=f"{out}/_s{i}.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y"] + sum([["-i", f"{out}/_s{i}.png"] for i in range(len(ts))], []) + ["-filter_complex", f"hstack={len(ts)},scale=-1:760", out + "/check.png"], check=True)
        if bad: raise SystemExit("NOT OK\n" + "\n".join(bad))
        if not stills:
            ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-", "-i", out + "/_a.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-14:TP=-1.5", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out + "/reel.part.mp4"], stdin=subprocess.PIPE)
            for i in range(int(T*FPS)): pg.evaluate("t=>draw(t)", i/FPS); ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
            ff.stdin.close(); assert ff.wait() == 0; os.replace(out + "/reel.part.mp4", out + "/reel.mp4")
        b.close()
    for q in os.listdir(out):
        if q.startswith("_"): os.remove(f"{out}/{q}")
    print("OK")
main(sys.argv[1], sys.argv[2], "--stills" in sys.argv)
