"""Secret words typed in the middle of a run.
The P key is also the pause prank, and it used to swallow the letter, so 'pints', 'poison' and 'pucifer' could not be typed mid-run."""
import asyncio, os, sys
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); F = os.path.abspath(os.path.join(HERE, '..', 'index.html'))
fails = []
def rep(ok, name, why=''):
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ': ' + str(why)))
    if not ok: fails.append(name)

async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        ctx = await b.new_context(viewport={'width': 1000, 'height': 560}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file://' + F)
        await pg.evaluate("localStorage.setItem('knobRunnerCaptcha','1');localStorage.setItem('knobRunnerLang','en')")
        await pg.reload(); await pg.wait_for_function("typeof state!=='undefined'&&state!=='loading'", timeout=60000)
        await pg.wait_for_timeout(500); await pg.evaluate("mdOpen()&&closeMd()")
        await pg.keyboard.press('Space'); await pg.wait_for_timeout(300); await pg.evaluate("obs=[];spawnIn=1e9")
        await pg.keyboard.type('pints'); await pg.wait_for_timeout(150)
        r = await pg.evaluate("[state,piss,pauseT]"); rep(r[0] == 'run' and r[1] == 5 and r[2] == 0, 'pints mid-run gives 5 pisses and leaves no pause', r)
        await pg.keyboard.type('pucifer'); await pg.wait_for_timeout(150)
        r = await pg.evaluate("[walkers.some(w=>w.type==='pucifer'),pauseT]"); rep(r[0] is True and r[1] == 0, 'pucifer mid-run summons the walker', r)
        await pg.keyboard.type('poison'); await pg.wait_for_timeout(150)
        r = await pg.evaluate("[poisonMode,pauseT]"); rep(r[0] is True and r[1] == 0, 'poison mid-run opens the picker', r)
        await pg.keyboard.type('poison'); await pg.wait_for_timeout(150)
        rep(await pg.evaluate("poisonMode") is False, 'poison again closes it')
        await pg.keyboard.press('p'); await pg.wait_for_timeout(100)
        r = await pg.evaluate("pauseT"); rep(r > 0, 'P on its own is still the pause prank', r)
        rep(not errs, 'no page errors', errs)
        await ctx.close(); await b.close()
    print('SECRET WORDS ' + ('PASS' if not fails else 'FAIL')); sys.exit(1 if fails else 0)
asyncio.run(main())
