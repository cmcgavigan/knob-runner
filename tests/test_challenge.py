"""Challenge-link test ("Slag a mate"). Usage: python3 tests/test_challenge.py"""
import asyncio, os, sys
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
F = 'file://' + os.path.abspath(os.path.join(HERE, '..', 'index.html'))
DIE = "board=[{n:'Mike Hunt',s:900},{n:'Ben Dover',s:800},{n:'Moist Gerald',s:700}];Math.random=()=>.99;scoreF=6;score=6;die('boob')"
fails = []
def rep(ok, name, why=''):
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ': ' + why))
    if not ok: fails.append(name)

async def open_page(browser, query='', init=None, lang='en'):
    ctx = await browser.new_context(viewport={'width': 1000, 'height': 560})
    pg = await ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto(F)
    await pg.evaluate(f"localStorage.setItem('knobRunnerCaptcha','1');localStorage.setItem('knobRunnerLang','{lang}')")
    if init: await pg.add_init_script(init)
    await pg.goto(F + query)
    await pg.wait_for_function("typeof state!=='undefined'&&state!=='loading'", timeout=60000)
    await pg.evaluate("mdOpen()&&closeMd()")
    return ctx, pg, errs

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx, pg, errs = await open_page(b, '?s=120&n=1')
        v = await pg.evaluate("JSON.stringify(challenge)")
        rep(v == '{"s":120,"n":1,"beaten":false}', '1 valid link parsed', v)
        rep(not errs, '1 no errors', str(errs)); await ctx.close()

        for q in ['?s=abc&n=1', '?s=-5&n=1', '?s=0&n=1', '?s=120&n=9999', '?s=1e9&n=1', '?s=120', '?n=1', '?s=120&n=%3Cscript%3E']:
            ctx, pg, errs = await open_page(b, q)
            v = await pg.evaluate("challenge")
            rep(v is None and not errs, '2 junk ' + q, f'{v} {errs}'); await ctx.close()

        ctx, pg, errs = await open_page(b, '?s=5&n=1')
        await pg.keyboard.press('Space'); await pg.evaluate("obs=[];spawnIn=1e9")
        await pg.wait_for_timeout(300)
        await pg.evaluate("scoreF=6")
        try:
            await pg.wait_for_function("challenge.beaten===true", timeout=5000)
            r = await pg.evaluate("[!!ach.chalBeat,bubble&&bubble.text]")
            rep(r[0] and r[1] == 'Up yours, Ben Dover!', '3 beaten', str(r))
        except Exception as e:
            rep(False, '3 beaten', str(e)[:200])
        rep(not errs, '3 no errors', str(errs)); await ctx.close()

        SHARE = "navigator.share=d=>{window.__shared=d;return Promise.resolve()}"
        ctx, pg, errs = await open_page(b, '?s=5&n=1', SHARE)
        d = await pg.evaluate("getComputedStyle($('slb')).display")
        rep(d == 'none', '4 hidden on start', d)
        await pg.evaluate("localStorage.removeItem('knobRunnerAlias')")
        await pg.evaluate(DIE); await pg.wait_for_timeout(600)
        await pg.evaluate("mdOpen()&&closeMd()"); await pg.wait_for_timeout(200)
        d = await pg.evaluate("getComputedStyle($('slb')).display")
        rep(d != 'none', '4 visible when dead', d)
        await pg.click('#slb'); await pg.wait_for_timeout(300)
        r = await pg.evaluate("[window.__shared&&__shared.url,window.__shared&&__shared.text,localStorage.knobRunnerAlias,NAMES.length,!!ach.chalSent]")
        url, text, al, nn, sent = r
        ok = bool(url) and url.startswith('https://cmcgavigan.github.io/knob-runner/?s=') and url.endswith('?s=6&n=' + str(al)) and url.count('?') == 1 and str(al).isdigit() and 0 <= int(al) < nn
        rep(ok, '4 share url', str(r))
        rep(bool(text) and '6' in text and sent, '4 share text and ach', str(r))
        rep(not errs, '4 no errors', str(errs)); await ctx.close()

        ctx, pg, errs = await open_page(b, '', "navigator.share=()=>Promise.reject(new DOMException('x','AbortError'))")
        await pg.evaluate(DIE); await pg.wait_for_timeout(600)
        await pg.evaluate("mdOpen()&&closeMd()"); await pg.wait_for_timeout(200)
        await pg.click('#slb'); await pg.wait_for_timeout(400)
        mo = await pg.evaluate("mdOpen()")
        rep(not errs and mo is False, '5 cancelled share', f'{errs} {mo}'); await ctx.close()

        # share sheet exists but is refused (an embedded copy, a browser with no share targets): fall back to copying, then to the copy box
        REFUSE = "navigator.share=()=>Promise.reject(new DOMException('x','NotAllowedError'));"
        ctx, pg, errs = await open_page(b, '', REFUSE + "Object.defineProperty(navigator,'clipboard',{value:{writeText:t=>{window.__clip=t;return Promise.resolve()}},configurable:true});")
        await pg.evaluate(DIE); await pg.wait_for_timeout(600)
        await pg.evaluate("mdOpen()&&closeMd()"); await pg.wait_for_timeout(200)
        await pg.click('#slb'); await pg.wait_for_timeout(400)
        r = await pg.evaluate("[window.__clip||'',notice&&notice.text]")
        rep('?s=6&n=' in r[0] and r[1] == 'Link copied.' and not errs, '5 refused share copies the link', f'{r} {errs}'); await ctx.close()
        ctx, pg, errs = await open_page(b, '', REFUSE + "Object.defineProperty(navigator,'clipboard',{value:{writeText:()=>Promise.reject(new Error('no'))},configurable:true});")
        await pg.evaluate(DIE); await pg.wait_for_timeout(600)
        await pg.evaluate("mdOpen()&&closeMd()"); await pg.wait_for_timeout(200)
        await pg.click('#slb'); await pg.wait_for_timeout(400)
        v = await pg.evaluate("$('slk')?$('slk').value:''")
        rep('?s=6&n=' in v and not errs, '5 refused share and clipboard shows the copy box', f'{v} {errs}'); await ctx.close()

        NOSHARE = "Object.defineProperty(navigator,'share',{value:undefined,configurable:true});"
        ctx, pg, errs = await open_page(b, '', NOSHARE + "Object.defineProperty(navigator,'clipboard',{value:{writeText:t=>{window.__clip=t;return Promise.resolve()}},configurable:true});")
        await pg.evaluate(DIE); await pg.wait_for_timeout(600)
        await pg.evaluate("mdOpen()&&closeMd()"); await pg.wait_for_timeout(200)
        await pg.click('#slb'); await pg.wait_for_timeout(400)
        r = await pg.evaluate("[window.__clip||'',notice&&notice.text]")
        rep('?s=6&n=' in r[0] and r[1] == 'Link copied.', '6 clipboard', str(r))
        rep(not errs, '6 no errors', str(errs)); await ctx.close()

        ctx, pg, errs = await open_page(b, '', NOSHARE + "Object.defineProperty(navigator,'clipboard',{value:undefined,configurable:true});")
        await pg.evaluate(DIE); await pg.wait_for_timeout(600)
        await pg.evaluate("mdOpen()&&closeMd()"); await pg.wait_for_timeout(200)
        await pg.click('#slb'); await pg.wait_for_timeout(400)
        v = await pg.evaluate("$('slk')?$('slk').value:''")
        rep('?s=6&n=' in v, '6 fallback input', v)
        await pg.evaluate("[...document.querySelectorAll('#mdb button')].pop().click()")
        rep(await pg.evaluate("mdOpen()") is False and not errs, '6 fallback closes', str(errs)); await ctx.close()

        for L in ['fr', 'it', 'de', 'ar']:
            ctx, pg, errs = await open_page(b, '', None, L)
            r = await pg.evaluate("""[tr('SLAG A MATE')!=='SLAG A MATE',tr('TO BEAT: 120')!=='TO BEAT: 120',
              !tr('Ben Dover got 120. Beat it, ya gobshite.').includes('gobshite'),!tr('Up yours, Ben Dover!').includes('Up yours')]""")
            rep(all(r) and not errs, '7 translated ' + L, f'{r} {errs}'); await ctx.close()
        await b.close()
    print('CHALLENGE PASS' if not fails else 'CHALLENGE FAIL: ' + ', '.join(fails))
    sys.exit(1 if fails else 0)
asyncio.run(main())
