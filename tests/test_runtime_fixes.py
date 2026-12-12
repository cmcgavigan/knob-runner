"""Runtime fixes test (Task 2). Checks the DARK MODE button does not churn the DOM each frame,
and that hiding the tab suspends audio and that returning freezes a live run briefly.
Fails on any JavaScript error.

Usage:  python3 tests/test_runtime_fixes.py [path/to/index.html]     (default: ../index.html)
Prints PASS or FAIL per check, then RUNTIME FIXES PASS or RUNTIME FIXES FAIL. Exit code 0 or 1.
"""
import asyncio, os, sys
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
args = [a for a in sys.argv[1:] if a.endswith('.html')]
F = os.path.abspath(args[0] if args else os.path.join(HERE, '..', 'index.html'))
results = []

def report(name, ok, why=''):
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'} {name}" + ('' if ok else f": {why}"), flush=True)

async def open_page(browser, lang, errs):
    ctx = await browser.new_context(viewport={'width': 1000, 'height': 560})
    pg = await ctx.new_page()
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto('file://' + F)
    await pg.evaluate(f"localStorage.setItem('knobRunnerCaptcha','1');localStorage.setItem('knobRunnerLang','{lang}')")
    await pg.reload()
    await pg.wait_for_function("typeof state!=='undefined'&&state!=='loading'", timeout=60000)
    await pg.wait_for_timeout(300)
    await pg.evaluate("mdOpen()&&closeMd()")
    await pg.wait_for_timeout(300)
    return ctx, pg

async def check(name, fn):
    try:
        ok, why = await fn()
        report(name, ok, why)
    except Exception as e:
        report(name, False, f"check crashed: {e!r}"[:300])

async def main():
    errs = []
    async with async_playwright() as pw:
        b = await pw.chromium.launch()

        # French start screen: DARK MODE button
        ctx, pg = await open_page(b, 'fr', errs)
        ev = pg.evaluate

        async def c1():
            await ev("window.__mut=0;new MutationObserver(m=>__mut+=m.length).observe($('ui'),{childList:true,subtree:true,characterData:true})")
            await pg.wait_for_timeout(1000)
            mut = await ev("__mut")
            label = await ev("$('lgb').textContent")
            want = await ev("tr('DARK MODE')")
            if mut != 0:
                return False, f"{mut} DOM mutations in 1 s on the start screen"
            if label != want or label == 'DARK MODE':
                return False, f"label is {label!r}, expected translated {want!r}"
            return True, ''
        await check("1. no DOM churn on start screen, DARK MODE label translated", c1)

        async def c2():
            await pg.click('#lgb')
            await pg.wait_for_timeout(300)
            dm = await ev("darkMode")
            label = await ev("$('lgb').textContent")
            on = await ev("tr('LIGHTS ON')")
            if dm is not True or label != on:
                return False, f"after 1 click darkMode={dm}, label={label!r}, expected {on!r}"
            await pg.click('#lgb')
            await pg.wait_for_timeout(300)
            label = await ev("$('lgb').textContent")
            off = await ev("tr('DARK MODE')")
            if label != off:
                return False, f"after 2 clicks label={label!r}, expected {off!r}"
            return True, ''
        await check("2. DARK MODE button toggles label both ways", c2)
        await ctx.close()

        # English safe run: tab hidden and returned
        ctx, pg = await open_page(b, 'en', errs)
        ev = pg.evaluate

        async def c3():
            await pg.keyboard.press('Space')
            await pg.wait_for_timeout(400)
            await ev("obs=[];spawnIn=1e9;audio();Object.defineProperty(document,'hidden',{configurable:true,get:()=>window.__hid===true})")
            await ev("__hid=true;document.dispatchEvent(new Event('visibilitychange'))")
            await pg.wait_for_timeout(300)
            acs = await ev("ac.state")
            if acs != 'suspended':
                return False, f"audio context is {acs!r} after hiding, expected 'suspended'"
            pt, st = await ev("__hid=false;document.dispatchEvent(new Event('visibilitychange'));[pauseT,state]")
            if not (pt >= 80 and st == 'run'):
                return False, f"after return pauseT={pt}, state={st!r}, expected pauseT>=80 and state 'run'"
            d0 = await ev("dist")
            await pg.wait_for_timeout(600)
            d1 = await ev("dist")
            if d1 != d0:
                return False, f"run moved during the 1.5 s freeze: dist {d0} -> {d1}"
            try:
                await pg.wait_for_function(f"dist>{d0}", timeout=15000)
            except Exception:
                return False, f"run did not resume: dist stayed at {d0} for 15 s"
            return True, ''
        await check("3. hide suspends audio, return freezes run 1.5 s then resumes", c3)
        await ctx.close()

        # English start screen and death screen, fresh page
        ctx, pg = await open_page(b, 'en', errs)
        ev = pg.evaluate

        async def c4():
            st0 = await ev("state")
            if st0 != 'idle':
                return False, f"expected start screen state 'idle', got {st0!r}"
            await ev("Object.defineProperty(document,'hidden',{configurable:true,get:()=>window.__hid===true})")
            await ev("__hid=true;document.dispatchEvent(new Event('visibilitychange'))")
            await pg.wait_for_timeout(100)
            pt = await ev("__hid=false;document.dispatchEvent(new Event('visibilitychange'));pauseT")
            if pt != 0:
                return False, f"start screen: pauseT={pt} after return, expected 0"
            await ev("board=[{n:'Mike Hunt',s:900},{n:'Ben Dover',s:800},{n:'Moist Gerald',s:700}];Math.random=()=>.99;scoreF=6;score=6;die('boob')")
            await pg.wait_for_timeout(300)
            await ev("__hid=true;document.dispatchEvent(new Event('visibilitychange'))")
            await pg.wait_for_timeout(100)
            pt, st = await ev("__hid=false;document.dispatchEvent(new Event('visibilitychange'));[pauseT,state]")
            if not (pt == 0 and st == 'dead'):
                return False, f"death screen: pauseT={pt}, state={st!r}, expected 0 and 'dead'"
            return True, ''
        await check("4. no freeze on start screen or death screen", c4)

        await ctx.close()
        await b.close()

    report("5. no page errors", not errs, f"page errors: {errs[:5]}")
    good = all(results)
    print('RUNTIME FIXES PASS' if good else 'RUNTIME FIXES FAIL', flush=True)
    sys.exit(0 if good else 1)

asyncio.run(main())
