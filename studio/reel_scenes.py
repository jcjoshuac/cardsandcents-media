import asyncio
from playwright.async_api import async_playwright

INK, PAPER, GREEN, GOLD = "#0F2A22", "#F4F7F5", "#1F8A5B", "#F2B544"
MUTED_D, LINE_D, CARD = "#A8BDB4", "#2A4A3F", "#16352B"
HD = "font-family:'Space Grotesk',Inter,sans-serif"
G = lambda t: f'<span style="color:{GOLD}">{t}</span>'

CONTACTLESS = ('<svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="#E9F2EE" stroke-width="1.6" stroke-linecap="round">'
               '<path d="M8 8.5a5 5 0 0 1 0 7"/><path d="M11.5 6a8.5 8.5 0 0 1 0 12"/><path d="M15 3.5a12 12 0 0 1 0 17"/></svg>')

def card(name, w=720):
    return (f'<div style="width:{w}px;height:{int(w*0.63)}px;border-radius:36px;background:{CARD};border:3px solid {LINE_D};box-sizing:border-box;'
            f'padding:48px;display:flex;flex-direction:column;justify-content:space-between;box-shadow:0 30px 60px rgba(0,0,0,.35)">'
            f'<div style="display:flex;justify-content:space-between;align-items:center"><div style="width:100px;height:74px;border-radius:14px;background:{GOLD}"></div>{CONTACTLESS}</div>'
            f'<div style="{HD};font-weight:700;font-size:48px;color:#fff">{name}</div></div>'
            f'<div style="font-size:22px;color:{MUTED_D};margin-top:14px;text-align:center">Illustration, not the actual card design</div>')

def scene(kicker, body, step=None, total=7):
    dots = ''.join(f'<div style="width:{36 if i==step else 12}px;height:12px;border-radius:6px;background:{GOLD if i==step else LINE_D}"></div>' for i in range(total)) if step is not None else ''
    return f'''<div style="width:1080px;height:1920px;background:{INK};color:#fff;font-family:Inter,sans-serif;box-sizing:border-box;
      padding:220px 150px 420px 90px;display:flex;flex-direction:column;position:relative">
      <div style="display:flex;align-items:center;gap:14px;{HD};font-weight:700;font-size:30px;letter-spacing:4px">
        <div style="width:22px;height:22px;border-radius:50%;background:{GOLD}"></div>CARDS &amp; CENTS</div>
      <div style="display:flex;gap:10px;margin-top:28px">{dots}</div>
      <div style="flex-grow:1;display:flex;flex-direction:column;justify-content:center;gap:36px">
        <div style="display:flex"><div style="{HD};font-weight:700;font-size:28px;letter-spacing:3px;color:{GOLD};border:3px solid {GOLD};border-radius:999px;padding:12px 26px">{kicker}</div></div>
        {body}
      </div></div>'''

H = lambda t, s=96: f'<div style="{HD};font-weight:700;font-size:{s}px;line-height:1.08;letter-spacing:-1px">{t}</div>'
P = lambda t, s=42, c=MUTED_D: f'<div style="font-size:{s}px;line-height:1.35;color:{c}">{t}</div>'
chips = lambda items: '<div style="display:flex;flex-wrap:wrap;gap:18px">' + ''.join(
    f'<div style="border:3px solid {LINE_D};background:{CARD};border-radius:999px;padding:18px 30px;font-size:40px;font-weight:600">{t}</div>' for t in items) + '</div>'

SCENES = [
    ("hook", scene("THE CARD FILES #1",
        f'<div style="display:flex;flex-direction:column;align-items:center">{card("HSBC Revolution")}</div>' +
        H(f"HSBC Revolution in {G('30 seconds')}", 100))),
    ("earn", scene("THE GOOD", H(f"{G('4 miles')} per dollar", 120) +
        P("On online and contactless spend: dining, shopping, travel, taxis and memberships") +
        H(f"{G('S$0')} annual fee. For life.", 72), 1)),
    ("cap", scene("CATCH #1", H(f"Bonus capped at {G('S$1,000')} a month", 100) +
        P("Calendar month, not statement month. Above that, you earn 0.4 mpd.") , 2)),
    ("kf", scene("CATCH #2", H(f"Collect KrisFlyer? It's {G('3.33 mpd')}", 100) +
        P("4 mpd assumes a 2.5:1 transfer (Asia Miles and others). KrisFlyer converts at 3:1.") , 3)),
    ("excl", scene("CATCH #3", H("No bonus on", 100) +
        chips(["Supermarkets", "Fast food", "Travel agencies", "SimplyGo", "Petrol"]) +
        P("In store, only tapping earns 4 mpd. Inserting or swiping earns 0.4 mpd."), 4)),
    ("cost", scene("COSTS TO KNOW", H(f"{G('27.8%')} interest", 110) + P("if you don't pay in full") +
        H(f"{G('3.25%')} FX fee", 110) + P("on foreign currency spend"), 5)),
    ("verdict", scene("THE VERDICT",
        H(f"Great for taps and online spend, {G('under S$1,000 a month.')}", 84) +
        P("Full breakdown in our carousel. Save this and send it to the friend who taps for everything.", 40, "#fff") +
        P("Info as of 30 Nov 2026 from HSBC Singapore and Mainly Miles. Check HSBC's T&amp;Cs. Education, not financial advice. Not sponsored.", 28), 6)),
]

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 1080, "height": 1920})
        for name, html in SCENES:
            await pg.set_content(f'<html><body style="margin:0">{html}</body></html>')
            await pg.evaluate("document.fonts.ready")
            await pg.screenshot(path=f"/home/claude/reel/{name}.png")
        await b.close()


