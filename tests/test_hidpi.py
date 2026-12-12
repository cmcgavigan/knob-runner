"""Hidpi canvas test. Checks A-E from the plan.
Check D calibration (mean absolute difference per channel, 0-255, S=1 picture vs S=2 picture resized to 800x240):
  scene   correct   broken(mutation)                         threshold
  idle    0.610     n/a (no mutation touches it)             2.0 (chosen: ~3x correct)
  acid    0.986     6.862 (strip draw uses game units)       3.92 (midpoint)
  ether   0.252     3.879 (flip drawImage without W,H)       2.07 (midpoint)
Broken/correct ratios: acid 7x, ether 15x. Share of pixels differing by >60 levels was also printed
(correct 0.0035/0.0000, broken 0.0408/0.0202) but plain mean separates clearly, so the mean is the measure.
"""
import os, io, sys, asyncio
from playwright.async_api import async_playwright
from PIL import Image, ImageChops
import base64
HERE = os.path.dirname(os.path.abspath(__file__))
F = 'file://' + os.path.abspath(os.path.join(HERE, '..', 'index.html'))
CAL = {'idle': 2.0, 'acid': 3.92, 'ether': 2.07}   # max allowed mean difference per scene
fails = []
def check(name, ok, why=''):
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ': ' + str(why)), flush=True)
    if not ok: fails.append(name)

def img(url):
    return Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGB')
def measure(a, b):
    b = b.resize(a.size, Image.LANCZOS)
    d = ImageChops.difference(a, b)
    px = list(d.get_flattened_data() if hasattr(d,"get_flattened_data") else list(d.getdata())); n = len(px) * 3
    mean = sum(sum(p) for p in px) / n
    big = sum(1 for p in px for v in p if v > 60) / n
    return mean, big

async def page(b, w, h, dsf, errs):
    ctx = await b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=dsf)
    pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto(F)
    await pg.evaluate("localStorage.knobRunnerCaptcha='1';localStorage.knobRunnerLang='en'")
    await pg.reload()
    await pg.wait_for_function("typeof state!=='undefined'&&state!=='loading'", timeout=60000)
    await pg.evaluate("mdOpen()&&closeMd()")
    await pg.wait_for_timeout(300)
    return ctx, pg

async def main():
    errs = []
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        ctx, pg = await page(b, 844, 390, 3, errs)
        r = await pg.evaluate("[c.width,c.height,S,Math.round(c.getBoundingClientRect().width)]")
        check('A phone 844x390 @3x', r == [1600, 480, 2, 844], r)
        res = {}
        for scene, setup in [('idle', ''), ('acid', 'fx.lsd=300;'), ('ether', 'eth=0.4;')]:
            await pg.evaluate("requestAnimationFrame=()=>0")
            await pg.wait_for_timeout(100)
            if scene != 'idle':
                await pg.keyboard.press('Space'); await pg.wait_for_timeout(100)
                await pg.evaluate("obs=[];spawnIn=1e9")
            await pg.evaluate(setup)
            a = await pg.evaluate("(()=>{fit(1);draw();return c.toDataURL()})()")
            bb = await pg.evaluate("(()=>{fit(2);draw();return c.toDataURL()})()")
            res[scene] = measure(img(a), img(bb))
            print(f"  D {scene}: mean={res[scene][0]:.3f} big={res[scene][1]:.4f}")
            await pg.reload()
            await pg.wait_for_function("typeof state!=='undefined'&&state!=='loading'", timeout=60000)
            await pg.evaluate("mdOpen()&&closeMd()"); await pg.wait_for_timeout(200)
        for scene, (m, bg) in res.items():
            check('D same picture ' + scene, m <= CAL[scene], f'mean={m:.3f} limit={CAL[scene]}')
        r = await pg.evaluate("(()=>{fit(1);fit();return S})()")
        check('E fit() restores S=2', r == 2, r)
        check('no page errors (phone)', not errs, errs[:3])
        await ctx.close()
        for name, w, h, d, exp in [('B 1000x560 @1x', 1000, 560, 1, [800, 240, 1]), ('C 1000x560 @2x', 1000, 560, 2, [1600, 480, 2])]:
            e2 = []
            ctx, pg = await page(b, w, h, d, e2)
            r = await pg.evaluate("[c.width,c.height,S]")
            check(name, r == exp and not e2, (r, e2[:3]))
            await ctx.close()
        await b.close()
    print('HIDPI PASS' if not fails else 'HIDPI FAIL'); sys.exit(1 if fails else 0)
asyncio.run(main())
