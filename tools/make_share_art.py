"""Makes og.png and the three icons from the built index.html, using the game's own drawPlayer().
Run: python3 src/build.py && python3 tools/make_share_art.py"""
import base64, os
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
JOBS = [('og.png', 1200, 630), ('icon-180.png', 180, 180), ('icon-192.png', 192, 192), ('icon-512.png', 512, 512)]
JS = """([name,w,h])=>{
  requestAnimationFrame=()=>0;
  c.width=w;c.height=h;x.setTransform(1,0,0,1,0,0);x.textBaseline='alphabetic';
  const draw=(gx,gy,s)=>{x.save();x.translate(gx,gy);x.scale(s,s);x.translate(-(p.x+18),-GROUND);drawPlayer();x.restore()};
  if(name==='og.png'){
    x.fillStyle='#f7f7f7';x.fillRect(0,0,w,h);
    x.fillStyle='#535353';x.fillRect(60,500,w-120,4);
    draw(300,500,6.5);
    x.textAlign='left';x.fillStyle='#535353';
    x.font='bold 96px "Courier New",monospace';x.fillText('KNOB RUNNER',500,250);
    x.font='30px "Courier New",monospace';x.fillText('starring Pucifer, the hard-as-nails',500,320);x.fillText('tardigrade',500,360);
    x.font='24px "Courier New",monospace';x.fillStyle='#8a8a8a';x.fillText('18+ \\u00b7 tap to play',500,430);
  }else{
    x.fillStyle='#ffd84a';x.fillRect(0,0,w,h);
    draw(w/2,h*0.86,h*0.78/62);
  }
  return c.toDataURL('image/png');}"""
with sync_playwright() as pw:
    br = pw.chromium.launch()
    pg = br.new_page(viewport={'width': 1000, 'height': 560})
    pg.goto('file://' + os.path.join(ROOT, 'index.html'))
    pg.evaluate("localStorage.knobRunnerCaptcha='1';localStorage.knobRunnerLang='en'")
    pg.reload(); pg.wait_for_function("typeof state!=='undefined'&&state!=='loading'", timeout=60000)
    pg.wait_for_timeout(500)
    for name, w, h in JOBS:
        d = pg.evaluate(JS, [name, w, h])
        open(os.path.join(ROOT, name), 'wb').write(base64.b64decode(d.split(',', 1)[1]))
        print('wrote', name, w, h)
    br.close()
