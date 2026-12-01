import asyncio, subprocess
exec(open(__import__('os').path.join(__import__('os').path.dirname(__file__),'reel_scenes.py')).read().split('async def main')[0])
REELS = {
 "Citi-Rewards-Reel": [
  ("c1", scene("THE CARD FILES #2", f'<div style="display:flex;flex-direction:column;align-items:center">{card("Citi Rewards")}</div>' + H(f"Citi Rewards in {G('30 seconds')}", 100)), 3.5),
  ("c2", scene("THE GOOD", H(f"{G('4 miles')} per dollar online", 110) + P("Shopping sites, online groceries, food delivery and ride-hailing. Plus clothes, shoes and bags in-store.") + H(f"Same {G('4 mpd')} to KrisFlyer", 64), 1, 7), 4.8),
  ("c3", scene("CATCH #1", H(f"Capped at {G('S$1,000')} a statement month", 96) + P("Statement month, not calendar month. Above the cap, you earn 0.4 mpd."), 2, 7), 4.5),
  ("c4", scene("CATCH #2", H(f"No bonus on {G('travel')}", 110) + P("Airlines, hotels and booking sites earn 0.4 mpd. So do in-app mobile wallet payments."), 3, 7), 4.8),
  ("c5", scene("CATCH #3", H(f"{G('S$196.20')} fee from year 2", 104) + P("Year 1 is free. After that, a waiver is on request and at Citi's discretion."), 4, 7), 4.5),
  ("c6", scene("COSTS TO KNOW", H(f"{G('S$27.25')} per transfer", 104) + P("to convert points to miles") + H(f"{G('3.25%')} FX fee", 104) + P("on foreign currency spend"), 5, 7), 4.5),
  ("c7", scene("THE VERDICT", H(f"Great for online spend, {G('up to S$1,000 a statement month.')}", 84) +
     P("Full breakdown in our carousel. Save this and send it to the friend who orders delivery every night.", 40, "#fff") +
     P("Info as of 1 Dec 2026 from Citibank Singapore and Mainly Miles. Check Citi's T&amp;Cs. Education, not financial advice. Not sponsored.", 28), 6, 7), 6.5)],
 "Statement-Month-Reel": [
  ("s1", scene("CARD BASICS", H(f"Calendar month vs statement month: {G('why it costs you miles')}", 96)), 3.5),
  ("s2", scene("CALENDAR MONTH", H(f"1st to the {G('last day')} of the month", 104) + P("1 Dec to 31 Dec. Simple."), 1, 6), 4.0),
  ("s3", scene("STATEMENT MONTH", H(f"Your {G('billing cycle')}", 110) + P("For example, 15 Dec to 14 Jan. It depends on when your card was approved."), 2, 6), 4.5),
  ("s4", scene("WHY IT MATTERS", H(f"Caps and minimum spends {G('reset')} on one of these", 92) + P("Track the wrong month and you can blow past a cap, or miss a minimum, without noticing."), 3, 6), 5.0),
  ("s5", scene("EXAMPLE", H("Same S$1,000 cap, different resets", 84) + P("HSBC Revolution: calendar month.", 44, "#fff") + P("Citi Rewards: statement month.", 44, "#fff") + P("Info as of 1 Dec 2026 from HSBC and Citi Singapore."), 4, 6), 5.0),
  ("s6", scene("THE FIX", H(f"Check your card's T&amp;Cs, then {G('track spend by that month')}", 88) +
     P("Save this, and send it to the friend who just maxed a cap mid-month.", 40, "#fff") + P("Education, not financial advice. Not sponsored.", 28), 5, 6), 6.0)],
}
async def shots():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width":1080,"height":1920})
        for scenes in REELS.values():
            for n, html, d in scenes:
                await pg.set_content(f'<html><body style="margin:0">{html}</body></html>'); await pg.evaluate("document.fonts.ready")
                await pg.screenshot(path=f"{n}.png")
        await b.close()
asyncio.run(shots())
xf = 0.4
for name, scenes in REELS.items():
    ins=[]; f=[]
    for i,(n,_,d) in enumerate(scenes):
        ins += ['-framerate','30','-i',f'{n}.png']
        f.append(f'[{i}:v]format=yuv420p,loop=-1:1,trim=duration={d},setpts=PTS-STARTPTS,fps=30[v{i}]')
    prev='v0'; off=0
    for i in range(1,len(scenes)):
        off += scenes[i-1][2]-xf; f.append(f'[{prev}][v{i}]xfade=transition=fade:duration={xf}:offset={off:.2f}[x{i}]'); prev=f'x{i}'
    total = sum(s[2] for s in scenes) - xf*(len(scenes)-1)
    f.append(f'[{prev}]fade=t=out:st={total-0.6:.2f}:d=0.6[vout]')
    k=len(scenes)
    cmd=['ffmpeg','-y','-loglevel','error']+ins+['-i','music.wav','-filter_complex',';'.join(f)+f';[{k}:a]atrim=duration={total:.2f},afade=t=out:st={total-1.5:.2f}:d=1.5[aout]',
         '-map','[vout]','-map','[aout]','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-r','30','-c:a','aac','-b:a','192k','-movflags','+faststart',f'tmp_{name}.mp4']
    r=subprocess.run(cmd)
    if r.returncode==0: subprocess.run(['mv',f'tmp_{name}.mp4',f'{name}.mp4'])
    print(name, r.returncode, round(total,1))
