"""Money Memo slide maker.
Usage: python3 memo/render.py post.json outdir
Writes outdir/1.png, 2.png ... (1080x1350). Exits non-zero if any text overflows, so a broken slide is never posted.

post.json:
{"tab":"Rates|Dates|Save|Deals|Markets",
 "slides":[
  {"type":"cover","lead":"OCBC 360 now pays","big":"2.75%","text":"one or two short lines","foot":"Swipe line"},
  {"type":"table","title":"What it's worth in a year","head":["Savings","Before","Now"],"rows":[["S$20,000","S$360","S$440"]],"note":"...","foot":"..."},
  {"type":"list","title":"Check these","items":[["Bold line","Plain line"]],"foot":"Source: ... As of ... Rates can change. Education, not financial advice. Not sponsored."}
 ]}
"""
import sys, json, html, os
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
TABS = {"Rates": ("#FFD60A", "#111"), "Dates": ("#FF7A3D", "#111"), "Save": ("#3DDC84", "#111"), "Deals": ("#FF9EC7", "#111"), "Markets": ("#1F45E0", "#fff")}
e = lambda s: html.escape(str(s).replace("'", "\u2019"))
CSS = """@font-face{font-family:Archivo;src:url('file://%s/fonts/Archivo.ttf');font-weight:100 900;font-stretch:62%% 125%%}
*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;background:BG;color:FG;font-family:Archivo}
.s{width:1080px;height:1350px;padding:72px;display:flex;flex-direction:column;justify-content:space-between}
.top{display:flex;justify-content:space-between;font-size:36px;font-weight:700}
.mid{display:flex;flex-direction:column;gap:34px}.lead{font-size:66px;font-weight:700;line-height:1.1;text-wrap:balance}
.big{font-weight:900;font-stretch:62%%;line-height:.86;letter-spacing:-6px;white-space:nowrap;width:max-content}
.text{font-size:50px;font-weight:600;line-height:1.22;text-wrap:pretty}h1{font-size:84px;font-weight:800;line-height:1.02;text-wrap:balance}
.row{display:grid;align-items:baseline;border-top:4px solid FG;padding:30px 0;font-size:50px;font-weight:600}.row b{font-weight:900}
.hd{border:0;padding:0 0 18px;font-size:36px}.it{border-top:4px solid FG;padding-top:26px;display:flex;flex-direction:column;gap:8px}
.it b{font-size:56px;font-weight:800;line-height:1.1}.it span{font-size:42px;font-weight:500;line-height:1.25;text-wrap:balance}
.foot{font-size:32px;font-weight:600;line-height:1.3;text-wrap:pretty}""" % HERE

def body(s):
    t = s["type"]
    if t == "cover": return f'<div class="lead">{e(s["lead"])}</div><div class="big">{e(s["big"])}</div><div class="text">{e(s["text"])}</div>'
    if t == "table":
        n = len(s["head"]); g = f'grid-template-columns:1.3fr{" 1fr"*(n-1)}'
        r = lambda c: "".join(f"<b>{e(x)}</b>" if i == n-1 else f"<span>{e(x)}</span>" for i, x in enumerate(c))
        return f'<h1>{e(s["title"])}</h1><div><div class="row hd" style="{g}">' + "".join(f"<span>{e(x)}</span>" for x in s["head"]) + "</div>" + "".join(f'<div class="row" style="{g}">{r(c)}</div>' for c in s["rows"]) + f'</div><div class="text" style="font-size:44px">{e(s.get("note",""))}</div>'
    if t == "list": return f'<h1>{e(s["title"])}</h1>' + "".join(f'<div class="it"><b>{e(a)}</b><span>{e(b)}</span></div>' for a, b in s["items"])
    raise SystemExit(f"unknown slide type {t}")

def main(src, out):
    d = json.load(open(src)); bg, fg = TABS[d["tab"]]; os.makedirs(out, exist_ok=True); bad = []
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1350})
        for i, s in enumerate(d["slides"], 1):
            f = os.path.abspath(f"{out}/_{i}.html")
            open(f, "w").write(f'<meta charset="utf-8"><style>{CSS.replace("BG", bg).replace("FG", fg)}</style><div class="s"><div class="top"><span>Money Memo</span><span>{e(d["tab"])}</span></div><div class="mid">{body(s)}</div><div class="foot">{e(s.get("foot",""))}</div></div>')
            pg.goto("file://" + f); pg.evaluate("document.fonts.ready")
            bad += pg.evaluate("""i=>{const q=document.querySelector('.big');if(q){let z=460;q.style.fontSize=z+'px';while(q.getBoundingClientRect().width>936&&z>120){z-=6;q.style.fontSize=z+'px'}}
              const o=[];if(!document.fonts.check('900 40px Archivo'))o.push('font missing');const m=document.querySelector('.mid').getBoundingClientRect(),t=document.querySelector('.top').getBoundingClientRect(),f=document.querySelector('.foot').getBoundingClientRect();
              if(m.top<t.bottom+20||m.bottom>f.top-20||f.bottom>1290)o.push('slide '+i+': too much text');
              document.querySelectorAll('.mid *,.foot').forEach(x=>{if(x.getBoundingClientRect().right>1012||x.scrollWidth>x.clientWidth+2&&x.clientWidth)o.push('slide '+i+': too wide: '+x.textContent.slice(0,30))});return o}""", i)
            pg.screenshot(path=f"{out}/{i}.png"); os.remove(f)
        b.close()
    if bad: raise SystemExit("NOT OK\n" + "\n".join(bad))
    print("OK", len(d["slides"]), "slides")
main(*sys.argv[1:3])
