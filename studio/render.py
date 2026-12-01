"""Render carousel slides to PNG. Usage: STUDIO_OUT=/tmp/studio python3 render.py <out_dir> [prefix ...]"""
import sys, os, re, asyncio
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import slides as gen
from playwright.async_api import async_playwright
out_dir = sys.argv[1] if len(sys.argv) > 1 else "out"; prefixes = sys.argv[2:]
os.makedirs(out_dir, exist_ok=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width':1080,'height':1350})
        for path,(t,html,w,h) in gen.slides.items():
            if prefixes and not any(path.startswith(x) for x in prefixes): continue
            inner = re.search(r'</helmet>\n(.*)\n</x-dc>', html, re.S).group(1)
            await pg.set_content('<!doctype html><html><head><meta charset="utf-8"><style>body{margin:0} h2,p{margin:0}</style></head><body>'+inner+'</body></html>')
            await pg.evaluate('document.fonts.ready')
            out = os.path.join(out_dir, path.replace('.dc.html','.png'))
            await pg.screenshot(path=out, clip={'x':0,'y':0,'width':w,'height':h}); print(out)
        await b.close()
asyncio.run(main())
