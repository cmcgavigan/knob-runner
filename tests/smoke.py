"""Smoke test. Opens every popup, ad, intro card and the death screen in each language.
Fails on any JavaScript error or any text left untranslated.

Usage:  python3 tests/smoke.py [path/to/index.html] [lang ...]     (default: ../index.html, all 5 languages)
Set KR_SHOTS=/some/dir to also save screenshots there.
Prints one line per language, then SMOKE PASS or SMOKE FAIL. Exit code 0 or 1.
"""
import asyncio, os, re, sys
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]
html = [a for a in args if a.endswith('.html')]
F = os.path.abspath(html[0] if html else os.path.join(HERE, '..', 'index.html'))
LANGS = [a for a in args if not a.endswith('.html')] or ['en', 'fr', 'it', 'de', 'ar']
SHOTS = os.environ.get('KR_SHOTS')

async def run(browser, L):
    ctx = await browser.new_context(viewport={'width': 1000, 'height': 560})
    pg = await ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.add_init_script("window.__miss=new Set()")
    await pg.goto('file://' + F)
    await pg.evaluate(f"localStorage.setItem('knobRunnerCaptcha','1');localStorage.setItem('knobRunnerLang','{L}')")
    await pg.reload()
    await pg.wait_for_function("typeof state!=='undefined'&&state!=='loading'", timeout=60000)
    ev = pg.evaluate; n = [0]
    async def shot(name):
        if SHOTS:
            n[0] += 1; await pg.screenshot(path=f'{SHOTS}/{L}_{n[0]:02d}_{name}.png')
    async def md(fn, wait=600, name=None):
        await ev("mdOpen()&&closeMd()"); await pg.wait_for_timeout(150); await ev(fn); await pg.wait_for_timeout(wait)
        if name: await shot(name)
    await pg.wait_for_timeout(500); await ev("mdOpen()&&closeMd()"); await pg.wait_for_timeout(300); await shot('start')
    await md("pSettings()", 4800, 'settings')
    await md("pRate()", 300); await ev("document.querySelectorAll('#rs span')[1].click()"); await pg.wait_for_timeout(900); await shot('rate')
    await md("pTerms()", 500, 'terms'); await ev("$('tcx').scrollTop=99999"); await pg.wait_for_timeout(300); await shot('terms_end')
    await md("pCredits()", 2500, 'credits')
    for i in range(14):
        await md(f"(()=>{{const r=Math.random;Math.random=()=>{i}/14+.001;try{{pAd()}}finally{{Math.random=r}}}})()", 300, 'ad' if i in (0, 7) else None)
    await md("pHelp()", 400, 'mammy'); await ev("for(let i=0;i<4;i++)$('phx')&&$('phx').click()"); await pg.wait_for_timeout(500)
    await md("pBack()", 500, 'back'); await md("pCaptcha()", 400, 'captcha'); await md("pCookie()", 400, 'cookie')
    await md("pUpdate()", 6500, 'update'); await md("pShare()", 6000, 'share')
    await md("pPro()", 400, 'pro'); await ev("$('pb').click()"); await pg.wait_for_timeout(1700)
    await md("pQuit()", 400, 'quit'); await ev("$('qy').click()"); await pg.wait_for_timeout(400); await shot('quit2')
    await md("pRevive()", 300); await md("pSelfie()", 800, 'selfie'); await ev("closeMd()")
    await ev("for(const k in ACH)award(k)"); await pg.wait_for_timeout(200); await shot('achievement')
    await ev("mdOpen()&&closeMd()"); await pg.keyboard.press('Space'); await pg.wait_for_timeout(400)
    for k in ['joint', 'bud', 'ether']:
        await ev(f"obs=[];spawnIn=1e9;intro={{k:'{k}',t:30}}"); await pg.wait_for_timeout(250); await shot('intro_' + k); await ev("intro=null")
    await ev("sign={x:300,txt:signTexts[0],w:0};sign.w=x.measureText(sign.txt).width+14;say(tr('Is it Friday yet?'))"); await pg.wait_for_timeout(200); await shot('sign')
    await ev("board=[{n:'Mike Hunt',s:900},{n:'Ben Dover',s:800},{n:'Moist Gerald',s:700}];scoreF=3;score=3;die('boob')"); await pg.wait_for_timeout(700)
    await ev("mdOpen()&&closeMd()"); await shot('dead')
    miss = await ev("[...__miss]")
    vals = await ev("LANG==='en'?[]:Object.values(I18N[LANG]||{})")
    vs = set(vals)
    tpls = [re.compile('^' + '(.+?)'.join(map(re.escape, v.split('{}'))) + '$', re.S) for v in vals if '{}' in v]
    def fine(m):
        return (len(re.findall('[A-Za-z]', m)) < 3 or m in vs or any(m in v for v in vals)
                or any(len(v) > 3 and v in m for v in vals) or any(t.match(m) for t in tpls))
    real = [m for m in miss if not fine(m)]
    await ctx.close()
    ok = not errs and not real
    print(f"{L} {'PASS' if ok else 'FAIL'}" + ('' if ok else f"  errors={errs[:5]}  untranslated={real[:25]}"), flush=True)
    return ok

async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        res = await asyncio.gather(*(run(b, L) for L in LANGS), return_exceptions=True)
        await b.close()
    for L, r in zip(LANGS, res):
        if isinstance(r, Exception): print(f"{L} FAIL  test crashed: {r!r}"[:400])
    good = all(r is True for r in res)
    print('SMOKE PASS' if good else 'SMOKE FAIL'); sys.exit(0 if good else 1)
asyncio.run(main())
