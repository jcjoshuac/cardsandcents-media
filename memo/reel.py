"""Money Memo Reel maker: illustrated Singapore scenes + narration + word-by-word captions + soft music.
Usage: python3 memo/reel.py reel.json outdir [--stills]
Writes outdir/reel.mp4 (1080x1920, 30fps) and outdir/check.png (the cover, then the end of every sentence). --stills makes check.png only.
Exits non-zero with NOT OK if any text does not fit or the length is outside 20-70s.

Setup, once per session:  pip install kokoro-onnx soundfile playwright numpy pillow
The voice files download automatically from the kokoro-onnx GitHub release into ~/.memo-voice/.

reel.json:  {"tab":"Rates|Dates|Save|Deals|Markets", "scenes":[ ... ]}
Every scene has "head" (paper sign at the top, about 3 to 8 words) and "say" (list of spoken sentences; also the captions). Scene types:
 duo    two people side by side. "place", "left" and "right": {"who","mood","pose","hold","wet","value","label","good":true|false|null}
 solo   one person with a sign.  "place", "who","mood","pose","hold", "value","label","good"
 list   a memo on the kopitiam table. "rows": [["SGD savings","yes"],["USD savings","no"]] : second item "yes" or "no" draws a tick or cross; any other text is printed.
        Always add the number of the sentence the row belongs to, so a tick or cross never appears over the wrong words: ["USD savings","no",2]
 stacks money piles to compare. "left" and "right": {"title","n":6,"ghost":2,"value","label","good"} : n bundles, the top `ghost` ones faded (make the ratio true to the numbers)
 date   a big wall calendar and one person. "place","who","mood","pose","hold","month":"JAN","day":"4", "value","label","good"
 end    the closing "Save this" card: the whole answer on one screen, worth a screenshot. "items": [3 things to check], "source": "Sources: ... "
Places:  street_rain (failed bank in the rain), hdb (sunny estate), kopitiam, bank, home (evening), mrt, marina (the bay at dusk)
People:  mei, jay (glasses), auntie, uncle, siti, ravi.  Moods: happy sad shock think calm.  Poses: down wave shrug hold umbrella point.  Hold: phone cash kopi bag card bill
Show the idea, don't just label it: an umbrella for "protected", a bill for a fee, a faded pile for money not covered. Change the place or the shot in every scene.
Movement, on any scene (use both often: something should change with every sentence):
 "shots": one per sentence, from wide, left, right, close. The camera moves there as the sentence starts. Default: wide, and left then right for stacks.
 "then": on a person, a list of changes for sentence 2, 3...: [{"mood":"shock"},{"pose":"shrug","mood":"sad"}]. Each builds on the one before, so people react to the story.
Write numbers as you want them read on screen ("S$100,000"); say_as() turns them into speech.
The first scene is the cover: it must show the whole hook from frame 1.
"""
import sys, json, html, os, re, subprocess, wave, urllib.request
import numpy as np
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import art
VO = "am_fenrir"; SPEED = 1.08; SR = 24000; FPS = 30
TABS = {"Rates": "#F6B93B", "Dates": "#E8573F", "Save": "#2F8F83", "Deals": "#D96C8A", "Markets": "#3F6E8C"}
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

CSS = """@font-face{font-family:Baloo;src:url('file://HERE/fonts/Baloo2.ttf');font-weight:400 800}
*{box-sizing:border-box;margin:0}body{width:1080px;height:1920px;background:#3A2A2A;color:#3A2A2A;font-family:Baloo;overflow:hidden}
.sc{position:absolute;inset:0;display:none;overflow:hidden}.cam{position:absolute;inset:0;transform-origin:0 0}.cam svg.art{position:absolute;inset:0;width:1080px;height:1920px}
.head{position:absolute;left:90px;right:90px;top:190px;display:flex;justify-content:center}.head>div{position:relative;background:#FFF6E3;padding:30px 48px 20px;border-radius:10px;transform:rotate(-1.4deg);box-shadow:0 12px 0 rgba(58,42,42,.16);font-size:84px;font-weight:800;line-height:.98;text-align:center;text-wrap:balance;max-width:900px}
.head>div:before{content:"";position:absolute;left:50%;top:-24px;width:190px;height:46px;margin-left:-95px;background:TAB;opacity:.9;transform:rotate(2deg)}
.sign{position:absolute;width:430px;background:#FFF6E3;border-radius:16px;box-shadow:0 12px 0 rgba(58,42,42,.2);padding:18px 20px 12px;text-align:center;border-top:18px solid #CDB9A0}.sign.y{border-top-color:#2F8F83}.sign.n{border-top-color:#E8573F}
.sign .v{font-weight:800;line-height:.95;white-space:nowrap;width:max-content;margin:4px auto 0}.sign.y .v{color:#1F7569}.sign.n .v{color:#C93F29}.sign .l{font-size:40px;font-weight:700;line-height:1.02}
.memo{position:absolute;left:100px;right:100px;top:0;background:#FFF6E3;border-radius:14px;box-shadow:0 16px 0 rgba(58,42,42,.18);padding:96px 54px 40px;transform:rotate(-1.2deg)}
.memo:before{content:"";position:absolute;left:0;right:0;top:0;height:60px;background:TAB;border-radius:14px 14px 0 0}.memo:after{content:"";position:absolute;left:70px;right:70px;top:20px;height:20px;background:radial-gradient(circle,#3A2A2A 9px,transparent 10px) 0 0/101px 20px}
.memo h2{font-size:86px;font-weight:800;line-height:.98;text-wrap:balance;margin-bottom:22px}
.row{display:flex;justify-content:space-between;align-items:center;gap:24px;border-top:5px dotted #CDB9A0;padding:20px 0 16px;font-size:60px;font-weight:700;line-height:1.02}.row b{font-weight:800}.row svg{width:84px;height:84px;flex:none}
.it{justify-content:flex-start}.it i{font-style:normal;flex:none;width:76px;height:76px;border-radius:50%;background:TAB;color:#FFF6E3;display:grid;place-items:center;font-size:52px;font-weight:800;padding-top:8px}
.save{position:absolute;right:-34px;top:74px;background:#E8573F;color:#FFF6E3;font-size:50px;font-weight:800;line-height:1;padding:24px 30px 12px;border-radius:14px;transform:rotate(7deg);box-shadow:0 8px 0 rgba(58,42,42,.2)}
.src{font-size:31px;font-weight:600;line-height:1.18;border-top:5px dotted #CDB9A0;padding-top:18px}
#cap{position:absolute;left:90px;right:90px;top:1352px;height:180px;display:flex;justify-content:center;align-items:center;z-index:5}#cap>div{background:#FFF6E3;border-radius:20px;padding:20px 32px 8px;box-shadow:0 10px 0 rgba(58,42,42,.22);display:flex;flex-wrap:wrap;justify-content:center;font-size:76px;font-weight:800;line-height:1.06}
#cap span{padding:0 11px;border-radius:12px}#cap .on{background:#FFD75E}
#grain{position:absolute;inset:0;background:url('GRAIN');mix-blend-mode:multiply;opacity:.5;z-index:6}"""
MARK = {"yes": '<svg viewBox="0 0 84 84"><circle cx="42" cy="42" r="40" fill="#2F8F83"/><path d="M22 44l14 15l27 -32" stroke="#FFF6E3" stroke-width="11" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>', "no": '<svg viewBox="0 0 84 84"><circle cx="42" cy="42" r="40" fill="#E8573F"/><path d="M27 27l30 30M57 27l-30 30" stroke="#FFF6E3" stroke-width="11" stroke-linecap="round"/></svg>'}

def scene_html(s):
    t = s["type"]; cls = lambda d: {True: "y", False: "n"}.get(d.get("good"), ""); head = f'<div class="head"><div>{e(s["head"])}</div></div>'
    sign = lambda d, x, y, w=430: f'<div class="sign {cls(d)}" style="left:{x-w//2}px;top:{y}px;width:{w}px"><div class="v fit" data-max="{w-44}" data-top="{132 if w>430 else 118}">{e(d["value"])}</div><div class="l">{e(d.get("label",""))}</div></div>'
    def who(d, x, y, k):
        o = []; c = dict(d); seq = [c] + [c := {**c, **t} for t in d.get("then", [])]
        for i, q in enumerate(seq): o.append(f'<g data-v="{i}" data-last="{int(i == len(seq)-1)}">{art.person(q["who"], x, y, k, q.get("mood", "happy"), q.get("pose", "down"), q.get("hold"), q.get("flip", False), q.get("wet", False))}</g>')
        return "".join(o)
    def stage(people, front, signs, place):
        bg, fr = art.place(place); v = 'viewBox="0 0 1080 1920"'
        return f'<div class="cam far"><svg class="art" {v}>{bg}</svg></div><div class="cam"><svg class="art" {v}>{people}</svg>{signs}</div><div class="cam near"><svg class="art" {v}>{fr}{front}</svg></div>' + head
    if t == "duo":
        k = .78 if "umbrella" in json.dumps(s) else .88
        return stage(who(s["left"], 285, 1300, k) + who(s["right"], 795, 1300, k), "", sign(s["left"], 285, 1106) + sign(s["right"], 795, 1106), s["place"])
    if t == "solo": return stage(who(s, 540, 1310, .98), "", sign(s, 540, 1070, 620) if s.get("value") else "", s["place"])
    if t == "date": return stage(art.calendar(e(s["month"]), e(s["day"]), 330, 640) + who(s, 800, 1300, .88), "", sign(s, 540, 1110, 620) if s.get("value") else "", s["place"])
    if t == "stacks":
        L, R = s["left"], s["right"]; c = lambda d: "#E98B84" if d.get("good") is not False else "#E0A15E"
        pl = lambda d, x: f'<g>{art.pile(x, 1060, d["n"], c(d), 250, d.get("ghost",0))}</g>'
        tl = lambda d, x: f'<div style="position:absolute;left:{x-215}px;width:430px;top:{1060-d["n"]*50-104}px;text-align:center;font-size:60px;font-weight:800;line-height:1;color:#FFF6E3;text-shadow:0 4px 0 rgba(58,42,42,.45)">{e(d["title"])}</div>'
        return stage(pl(L, 285) + pl(R, 785), "", tl(L, 285) + tl(R, 795) + sign(L, 285, 1096) + sign(R, 795, 1096), "table")
    bg, _ = art.place("table")
    if t == "list": inner = "".join(f'<div class="row st" data-b="{r[2] if len(r) > 2 else -1}" data-n="{sum(1 for q in s["rows"][:i] if len(q) > 2 and len(r) > 2 and q[2] == r[2])}"><span>{e(r[0])}</span>{MARK.get(r[1]) or f"<b>{e(r[1])}</b>"}</div>' for i, r in enumerate(s["rows"]))
    elif t == "end": inner = "".join(f'<div class="row it st" data-b="0" data-n="{i}"><i>{i}</i><span>{e(x)}</span></div>' for i, x in enumerate(s["items"], 1)) + f'<div class="src">{e(s["source"])}</div>'
    else: raise SystemExit(f"unknown scene {t}")
    return f'<div class="cam"><svg class="art" viewBox="0 0 1080 1920">{bg}</svg></div><div class="memo"><h2>{e(s["head"])}</h2>{inner}{"<div class=save>Save this</div>" if t == "end" else ""}</div>'

JS = """window.S=SCENES;window.C=CAPS;const sc=[...document.querySelectorAll('.sc')],cap=document.getElementById('cap');sc.forEach(x=>x.style.display='block');
document.querySelectorAll('.fit').forEach(q=>{let z=+q.dataset.top;const m=+q.dataset.max;q.style.fontSize=z+'px';while(q.getBoundingClientRect().width>m&&z>44){z-=3;q.style.fontSize=z+'px'}});
window.bad=[];const H=(q,i,t)=>bad.push('scene '+(i+1)+': '+t+': '+q.textContent.slice(0,40));
sc.forEach((x,i)=>{const m=x.querySelector('.memo');if(m){const h=m.offsetHeight;m.style.top=Math.max(170,(1330-h)/2+70)+'px';if(h>1130)H(m,i,'memo too long')}
 const h=x.querySelector('.head>div');if(h&&h.offsetHeight>300)H(h,i,'sign at the top too long');x.querySelectorAll('.sign').forEach(q=>{if(q.offsetHeight>232||q.scrollWidth>q.clientWidth+2)H(q,i,'sign does not fit')});x.querySelectorAll('.row span').forEach(q=>{if(q.scrollWidth>q.clientWidth+2||q.offsetHeight>140)H(q,i,'row too long')})});
const ez=x=>{x=Math.min(1,Math.max(0,x));return 1-Math.pow(1-x,3)},bk=x=>{x=Math.min(1,Math.max(0,x));const c=1.5;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};let last='';
window.draw=t=>{let k=S.findIndex(s=>t<s.t1);if(k<0)k=S.length-1;const s=S[k],u=t-s.t0,x=sc[k],f=k==0,D=s.t1-s.t0;
 sc.forEach((y,i)=>y.style.display=i==k?'block':'none');
 let bi=0;s.beats.forEach((b,i)=>{if(t>=b-.05)bi=i});const P={wide:[540,1],left:[300,1.2],right:[780,1.2],close:[540,1.14]},sh=i=>P[(s.shots||[])[Math.max(0,Math.min(i,(s.shots||[]).length-1))]||'wide'];const A=sh(bi-1),B=bi?sh(bi):A,w0=sh(0),q=bi?ez((t-s.beats[bi]+.05)/.45):1,M=bi?A:w0,N=bi?B:w0,fx=M[0]+(N[0]-M[0])*q,z=(M[1]+(N[1]-M[1])*q)*(1+.035*u/D);
 x.querySelectorAll('.cam').forEach(c=>{const d=c.classList.contains('far')?.5:c.classList.contains('near')?1.35:1,Z=1+(z-1)*d,X=540-(540+(fx-540)*d*(z>1.04?1:.0+(z-1)/.04))*Z;const tx=Math.min(0,Math.max(1080-1080*Z,X)),ty=1290-1290*Z;c.style.transform=`translate(${tx}px,${ty}px) scale(${Z})`});
 x.querySelectorAll('[data-v]').forEach(q=>{const i=+q.dataset.v;q.style.display=(bi==i||(+q.dataset.last&&bi>i))?'':'none'});x.style.opacity=f?1:Math.min(1,.25+u/.16);
 const h=x.querySelector('.head>div');if(h&&!f)h.style.transform=`rotate(-1.4deg) translateY(${(1-bk(u/.35))*-260}px)`;const m=x.querySelector('.memo');if(m&&!f)m.style.transform=`rotate(${-1.2-3*(1-bk(u/.4))}deg) translateY(${(1-bk(u/.4))*500}px)`;
 x.querySelectorAll('.sign').forEach((q,i)=>{const a=f?1:bk((u-.15-.35*i)/.35);q.style.transform=`scale(${Math.max(0,a)}) rotate(${(i?1:-1)*(1.5+.6*Math.sin(t*2+i))}deg)`});
 const st=x.querySelectorAll('.st');st.forEach((q,i)=>{const b=+(q.dataset.b??-1);const at=b===0?.15+.18*q.dataset.n:b>0?s.beats[b-1]-s.t0+.35*q.dataset.n:st.length<=s.beats.length?s.beats[i]-s.t0:.25+i*D*.62/st.length;const a=f?1:ez((u-at)/.25);q.style.opacity=a;const g=q.querySelector('svg,i');if(g)g.style.transform=`scale(${f?1:Math.max(0,bk((u-at-.12)/.3))})`});
 x.querySelectorAll('[data-pop]').forEach(q=>{const a=f?1:ez((u-.1-.07*q.dataset.pop)/.2);q.style.transform=`translateY(${(1-a)*-160}px)`;q.style.visibility=a>0?'visible':'hidden'});
 x.querySelectorAll('[data-a]').forEach(q=>{const a=q.dataset.a,p=+(q.dataset.ph||0);
  q.style.transform=a=='bob'?`scaleY(${1+.008*Math.sin(t*2.6+p)})`:a=='head'?`rotate(${2*Math.sin(t*1.7)}deg)`:a=='wave'?`rotate(${8*Math.sin(t*6)}deg)`:a=='sway'?`rotate(${2.2*Math.sin(t*1.3)}deg)`:a=='drift'?`translateX(${14*t%2000}px)`:a=='blink'?`scaleY(${(t%3.1)>2.98?.1:1})`:a=='rain'?`translate(${-((t*420)%480)}px,${(t*1700)%1920}px)`:a=='spin'?`rotate(${t*6}deg)`:a=='steam'?`translateY(${-8*Math.sin(t*1.6)}px)`:''});
 let c=C.filter(c=>c.a<=t).pop();if(!c)c=C[0];const key=c.w.join(' ')+c.i;if(key!=last){last=key;cap.innerHTML='';const d=document.createElement('div');c.w.forEach((w,i)=>{const q=document.createElement('span');q.textContent=w.replace(/'/g,'\\u2019');if(i==c.i)q.className='on';d.append(q)});cap.append(d)}}"""

def main(src, out, stills=False):
    from PIL import Image
    d = json.load(open(src)); os.makedirs(out, exist_ok=True); S = d["scenes"]; tab = TABS[d["tab"]]
    for s in S:
        if s["type"] == "stacks": s.setdefault("shots", ["left", "right"])
    v, caps, T = narrate(S); print(f"length {T:.1f}s")
    for s in S: print(f'  {s["t0"]:.1f}-{s["t1"]:.1f} {s["type"]}: {s["head"]}')
    g = np.random.default_rng(3).normal(238, 15, (480, 270)).clip(190, 255).astype(np.uint8); Image.fromarray(g).resize((1080, 1920), Image.BILINEAR).save(out + "/_g.png")
    css = CSS.replace("HERE", HERE).replace("TAB", tab).replace("GRAIN", "file://" + os.path.abspath(out + "/_g.png"))
    js = JS.replace("SCENES", json.dumps([{**{k: s[k] for k in ("t0", "t1", "beats")}, "shots": s.get("shots")} for s in S])).replace("CAPS", json.dumps(caps))
    f = os.path.abspath(out + "/_r.html"); open(f, "w").write(f'<meta charset="utf-8"><style>{css}</style><body>' + "".join(f'<div class="sc">{scene_html(s)}</div>' for s in S) + '<div id="cap"></div><div id="grain"></div></body>')
    v = v/np.abs(v).max()*.9; n = int(T*SR); v = np.pad(v, (0, max(0, n-len(v))))[:n]; m = music(n); m[-SR:] *= np.linspace(1, 0, SR); a = np.clip(v + .07*m, -1, 1)
    with wave.open(out + "/_a.wav", "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype(np.int16).tobytes())
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920}); pg.goto("file://" + f)
        pg.evaluate("Promise.all(['800 90px Baloo','700 60px Baloo','600 30px Baloo'].map(x=>document.fonts.load(x)))"); pg.evaluate(js); bad = pg.evaluate("bad")
        if not 20 <= T <= 70: bad.append(f"length {T:.0f}s is outside 20-70s")
        ts = [0.0] + [b - .12 for s in S for b in s["beats"][1:] + [s["t1"]-.05]]
        for i, t in enumerate(ts): pg.evaluate("t=>draw(t)", t); pg.screenshot(path=f"{out}/_s{i}.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y"] + sum([["-i", f"{out}/_s{i}.png"] for i in range(len(ts))], []) + ["-filter_complex", (f"xstack=inputs={len(ts)}:layout=" + "|".join(f"{(i%7)*1080}_{(i//7)*1920}" for i in range(len(ts))) + ":fill=black,scale=2000:-1"), out + "/check.png"], check=True)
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
