"""Share kit test: icons, link preview tags, manifest, service worker offline play, offline achievement."""
import functools, http.server, json, os, struct, sys, threading
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
fails = []
def ok(name, cond, why=''):
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ': ' + why))
    if not cond: fails.append(name)
GAG = 'No internet? Sound. No witnesses.'

# 1 files
files = ['og.png', 'icon-180.png', 'icon-192.png', 'icon-512.png', 'manifest.webmanifest', 'sw.js']
miss = [f for f in files if not os.path.isfile(os.path.join(ROOT, f))]
ok('1 files exist', not miss, 'missing ' + ', '.join(miss))
if not miss:
    from PIL import Image
    for f, sz in (('og.png', (1200, 630)), ('icon-180.png', (180, 180)), ('icon-192.png', (192, 192)), ('icon-512.png', (512, 512))):
        im = Image.open(os.path.join(ROOT, f))
        ok('1 size ' + f, im.size == sz, str(im.size))
        if f != 'og.png':
            a = im.convert('RGBA').getchannel('A')
            ok('1 opaque ' + f, a.getextrema()[0] == 255, 'alpha ' + str(a.getextrema()))
    n = os.path.getsize(os.path.join(ROOT, 'og.png'))
    ok('1 og.png size', n <= 300000, str(n))

# 2 tags + manifest
html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
D = 'A tardigrade in a hard hat legs it across a building site. Crude, daft, 18+. Tap to play, sound on.'
U = 'https://cmcgavigan.github.io/knob-runner/'
tags = [f'<meta name="description" content="{D}">', f'<meta property="og:description" content="{D}">',
 '<meta property="og:type" content="website">', '<meta property="og:site_name" content="Knob Runner">',
 '<meta property="og:title" content="Knob Runner">', f'<meta property="og:url" content="{U}">',
 f'<meta property="og:image" content="{U}og.png">', '<meta property="og:image:width" content="1200">',
 '<meta property="og:image:height" content="630">', '<meta name="twitter:card" content="summary_large_image">',
 '<link rel="icon" type="image/png" href="icon-192.png">', '<link rel="apple-touch-icon" href="icon-180.png">',
 '<link rel="manifest" href="manifest.webmanifest">', '<meta name="apple-mobile-web-app-capable" content="yes">',
 '<meta name="mobile-web-app-capable" content="yes">', '<meta name="apple-mobile-web-app-title" content="Knob Runner">',
 '<meta name="theme-color" content="#f7f7f7">']
bad = [t for t in tags if t not in html]
ok('2 head tags', not bad, 'missing ' + '; '.join(bad))
try:
    m = json.load(open(os.path.join(ROOT, 'manifest.webmanifest'), encoding='utf-8'))
    good = (m.get('name') == 'Knob Runner' and m.get('short_name') == 'Knob Runner' and m.get('start_url') == './' and m.get('scope') == './'
            and m.get('display') == 'fullscreen' and m.get('orientation') == 'landscape' and m.get('background_color') == '#f7f7f7'
            and m.get('theme_color') == '#f7f7f7' and {(i.get('sizes'), i.get('type')) for i in m.get('icons', [])} >= {('192x192', 'image/png'), ('512x512', 'image/png')})
    ok('2 manifest', good, json.dumps(m)[:200])
except Exception as e:
    ok('2 manifest', False, str(e))

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f'http://127.0.0.1:{srv.server_address[1]}/'
READY = "typeof state!=='undefined'&&state!=='loading'"
with sync_playwright() as pw:
    br = pw.chromium.launch()
    # 3 service worker offline
    ctx = br.new_context(viewport={'width': 1000, 'height': 560}); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(base)
    pg.evaluate("localStorage.knobRunnerCaptcha='1';localStorage.knobRunnerLang='en'")
    pg.reload(); pg.wait_for_function(READY, timeout=60000)
    try:
        pg.evaluate("navigator.serviceWorker.ready.then(()=>1)")
        pg.reload(); pg.wait_for_function(READY, timeout=60000)
        pg.wait_for_function("navigator.serviceWorker.controller!==null", timeout=20000)
        pg.wait_for_timeout(1500)
        ctx.set_offline(True)
        pg.reload(); pg.wait_for_function(READY, timeout=60000)
        ok('3 offline reload', True)
        pg.goto(base + '?s=5&n=1'); pg.wait_for_function(READY, timeout=60000)
        ok('3 offline query url', True)
        pg.evaluate("mdOpen()&&closeMd()")
        pg.wait_for_function(f"!!ach.offline&&bubble&&bubble.text===\"{GAG}\"", timeout=30000)
        ok('3 offline gag', True)
    except Exception as e:
        ok('3 offline', False, str(e)[:300])
    ok('3 no page errors', not errs, str(errs))
    ctx.close()
    # 4 file://
    ctx = br.new_context(viewport={'width': 1000, 'height': 560}); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    F = 'file://' + os.path.join(ROOT, 'index.html')
    pg.goto(F); pg.evaluate("localStorage.knobRunnerCaptcha='1';localStorage.knobRunnerLang='en'")
    pg.reload(); pg.wait_for_function(READY, timeout=60000); pg.wait_for_timeout(9000)
    ok('4 file no gag', pg.evaluate("ach.offline")  is None, '')
    ok('4 file no errors', not errs, str(errs))
    # 5 translations
    for L in ['fr', 'it', 'de', 'ar']:
        pg.evaluate(f"localStorage.knobRunnerLang='{L}'"); pg.reload(); pg.wait_for_function(READY, timeout=60000)
        r = pg.evaluate(f"[tr(\"{GAG}\"),tr(ACH.offline[0]),tr(ACH.offline[1])]")
        ok('5 translated ' + L, all(a != b for a, b in zip(r, [GAG] + ['No Signal, No Shame', 'Played with no internet. Like the dinosaur before ye.'])), str(r))
    ok('6 no page errors', not errs, str(errs))
    br.close()
srv.shutdown()
sys.exit(1 if fails else 0)
