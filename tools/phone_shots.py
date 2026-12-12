"""Phone-size screenshots for the integration look-over.
Usage: python3 phone_shots.py /abs/path/index.html /out/dir [lang]
iPhone-like landscape viewport (844x390 at 3 device pixels per CSS pixel), opened with a challenge link.
"""
import asyncio, os, sys
from playwright.async_api import async_playwright
F = os.path.abspath(sys.argv[1]); OUT = sys.argv[2]; L = sys.argv[3] if len(sys.argv) > 3 else 'en'
os.makedirs(OUT, exist_ok=True)

async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        ctx = await b.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=3, is_mobile=True, has_touch=True)
        pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file://' + F + '?s=120&n=1')
        await pg.evaluate(f"localStorage.setItem('knobRunnerCaptcha','1');localStorage.setItem('knobRunnerLang','{L}')")
        await pg.reload()
        await pg.wait_for_function("typeof state!=='undefined'&&state!=='loading'", timeout=60000)
        await pg.wait_for_timeout(700); await pg.evaluate("mdOpen()&&closeMd()"); await pg.wait_for_timeout(300)
        await pg.screenshot(path=f'{OUT}/{L}_1_start.png')
        await pg.touchscreen.tap(400, 150); await pg.wait_for_timeout(500); await pg.evaluate("spawnIn=1e9")
        await pg.wait_for_timeout(900); await pg.screenshot(path=f'{OUT}/{L}_2_run.png')
        await pg.evaluate("fx.lsd=400"); await pg.wait_for_timeout(500); await pg.screenshot(path=f'{OUT}/{L}_3_acid.png'); await pg.evaluate("fx.lsd=0")
        await pg.evaluate("board=[{n:'Mike Hunt',s:900},{n:'Ben Dover',s:800},{n:'Moist Gerald',s:700}];Math.random=()=>.99;scoreF=130;score=130;die('boob')")
        await pg.wait_for_timeout(900); await pg.evaluate("mdOpen()&&closeMd()"); await pg.wait_for_timeout(300)
        await pg.screenshot(path=f'{OUT}/{L}_4_dead.png')
        print(L, 'canvas', await pg.evaluate("[c.width,c.height,typeof S!=='undefined'?S:null]"), 'state', await pg.evaluate("state"), 'errors', errs)
        await b.close()
asyncio.run(main())
