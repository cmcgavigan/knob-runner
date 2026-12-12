import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();pg=await b.new_page(viewport={'width':1000,'height':560})
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
        await pg.goto('file://'+__import__('os').path.abspath(__import__('os').path.join(__import__('os').path.dirname(__file__),'..','index.html')));await pg.evaluate("localStorage.setItem('knobRunnerLang','en');localStorage.setItem('knobRunnerCaptcha','1')");await pg.reload()
        await pg.wait_for_timeout(1600);await pg.screenshot(path='/tmp/p_load.png')
        await pg.wait_for_timeout(3600);R={'after loading':await pg.evaluate("state")};await pg.evaluate("mdOpen()&&closeMd()");await pg.wait_for_timeout(200)
        R['ui bar shown']=await pg.evaluate("$('ui').classList.contains('on')")
        # each modal opens and closes
        async def settle():
            for i in range(60):
                if not await pg.evaluate("mdOpen()") and await pg.evaluate("$('ui').classList.contains('on')"):return
                await pg.wait_for_timeout(100)
            print('  !! did not settle, md html:',(await pg.inner_html('#mdb'))[:120])
        for a in ['help','settings','rate','terms','credits','quit']:
            await settle()
            await pg.click(f'#ui button[data-a="{a}"]');await pg.wait_for_timeout(300)
            print('  opened',a,await pg.evaluate("mdOpen()"),flush=True)
            R[a]=await pg.evaluate("mdOpen()")
            await pg.screenshot(path=f'/tmp/p_{a}.png')
            if a=='help':
                for i in range(4):await pg.click('#phx');await pg.wait_for_timeout(250)
                await pg.wait_for_timeout(1800);R['help closes after 4 hangups']=not await pg.evaluate("mdOpen()")
            elif a=='settings':
                await pg.wait_for_timeout(3600);R['settings says nah']='Nah' in await pg.inner_text('#mdb');await pg.click('#stc')
            elif a=='rate':
                await pg.click('#rs span');await pg.wait_for_timeout(2900);R['rate closed, liar award']=(not await pg.evaluate("mdOpen()"),await pg.evaluate("!!ach.liar"))
            elif a=='terms':
                R['agree disabled first']=await pg.is_disabled('#tca');await pg.check('#tck');await pg.click('#tca');await pg.wait_for_timeout(900)
            elif a=='credits':
                await pg.click('#mdb button')
            elif a=='quit':
                R['close q1']=await pg.inner_text('#qt')
                await pg.click('#qn');await pg.wait_for_timeout(200);R['lotion']=await pg.inner_text('#qt')
                pos=[]
                for i in range(5):
                    await pg.locator('#d1').dispatch_event('pointerdown');await pg.wait_for_timeout(120)
                    pos.append(await pg.evaluate("$('d1').style.left"))
                R['YES jumped 5 times']=len(set(p for p in pos if p))>=3
                await pg.wait_for_timeout(300);R['sticky YES']=await pg.inner_text('#d1');await pg.screenshot(path='/tmp/p_sticky.png')
                await pg.click('#d1');await pg.wait_for_timeout(300);R['black screen']=await pg.evaluate("!!$('blk')");await pg.screenshot(path='/tmp/p_black.png')
                await pg.mouse.click(20,300);await pg.wait_for_timeout(200);R['back jibe']=await pg.evaluate("bubble&&bubble.text")
        await settle()
        await pg.click('#fx');await pg.wait_for_timeout(300);R['second close text']=await pg.inner_text('#mdb');await pg.wait_for_timeout(1400)
        R['second close shuts']=await pg.evaluate("!!$('blk')");await pg.mouse.click(20,300);await pg.wait_for_timeout(200)
        # back shaving: wipe the whole canvas three times
        await settle()
        await pg.click('#ui button[data-a="back"]');await pg.wait_for_timeout(300)
        async def wipe():
            bb=await pg.locator('#bk').bounding_box()
            await pg.mouse.move(bb['x']+2,bb['y']+2);await pg.mouse.down()
            for row in range(0,23):
                y=bb['y']+row*bb['height']/22
                await pg.mouse.move(bb['x']+2,y);await pg.mouse.move(bb['x']+bb['width']-2,y,steps=12)
            await pg.mouse.up()
        for rnd in range(3):
            await wipe();await pg.wait_for_timeout(150)
            if rnd==0:await pg.screenshot(path='/tmp/p_back1.png')
            await pg.click('#bkn');await pg.wait_for_timeout(200)
        R['back finale']=await pg.inner_text('#bkt');await pg.screenshot(path='/tmp/p_backend.png')
        await pg.click('#bkb button');await pg.wait_for_timeout(200)
        # idle: sleep, cone, wake up prick
        await pg.evaluate("idleT=1790");await pg.wait_for_timeout(400);R['asleep']=await pg.evaluate("asleep")
        await pg.evaluate("idleT=2690");await pg.wait_for_timeout(1500);await pg.screenshot(path='/tmp/p_cone.png')
        await pg.evaluate("idleT=3590");await pg.wait_for_timeout(400);R['woke shouting']=await pg.evaluate("bubble&&bubble.text")
        # poke x10 -> crack ; hat x5 -> poison
        box=await pg.evaluate("(()=>{const r=c.getBoundingClientRect();return{x:r.left,y:r.top,w:r.width,h:r.height}})()")
        sx=box['w']/800; sy=box['h']/240
        for i in range(10):await pg.mouse.click(box['x']+77*sx,box['y']+(200-25)*sy);await pg.wait_for_timeout(60)
        R['crack']=await pg.evaluate("!!crack");await pg.screenshot(path='/tmp/p_crack.png')
        for i in range(5):await pg.mouse.click(box['x']+75*sx,box['y']+(200-52)*sy);await pg.wait_for_timeout(60)
        R['poison by hat']=await pg.evaluate("poisonMode")
        await pg.keyboard.type('poison');R['poison off by typing']=not await pg.evaluate("poisonMode")
        # run: pause, error 69, dark mode
        await pg.keyboard.press('Space');await pg.wait_for_timeout(300)
        await pg.evaluate("craic=1e9");d0=await pg.evaluate("dist");await pg.click('#pz');await pg.wait_for_timeout(1500)
        R['pause froze world']=abs(await pg.evaluate("dist")-d0)<1;R['pause line']=await pg.evaluate("bubble&&bubble.text")
        await pg.wait_for_timeout(1700)
        await pg.evaluate("err69={x:300,y:20,vx:.7,vy:.3,st:'err',t:0}");await pg.wait_for_timeout(300);await pg.screenshot(path='/tmp/p_err.png')
        await pg.evaluate("p.onGround=true");await pg.keyboard.press('Space');await pg.wait_for_timeout(200)
        R['error69 -> nice']=await pg.evaluate("err69&&err69.st");await pg.screenshot(path='/tmp/p_nice.png')
        await pg.evaluate("darkMode=true;flashIn=5");await pg.wait_for_timeout(250);await pg.screenshot(path='/tmp/p_darkflash.png')
        await pg.wait_for_timeout(700);await pg.screenshot(path='/tmp/p_dark.png');await pg.evaluate("darkMode=false")
        # fake record: force it
        await pg.evaluate("craic=0;board=[{n:'A',s:900},{n:'B',s:800},{n:'C',s:700}];Math._r=Math.random;Math.random=()=>0.1;scoreF=20;score=20;die('boob');Math.random=Math._r")
        await pg.wait_for_timeout(2600);R['fake box shown']=await pg.evaluate("fakeOn()");await pg.screenshot(path='/tmp/p_record.png')
        f1=await pg.evaluate("$('fk').style.left");await pg.hover('#fki');await pg.wait_for_timeout(250);f2=await pg.evaluate("$('fk').style.left")
        await pg.keyboard.type('abc');R['box ran away']=f1!=f2
        await pg.click('#fkc');await pg.wait_for_timeout(400);R['looser stamp']=await pg.evaluate("!!stamp");await pg.screenshot(path='/tmp/p_looser.png')
        await pg.wait_for_timeout(3000)
        # ad
        await pg.evaluate("pAd()");await pg.wait_for_timeout(300);await pg.screenshot(path='/tmp/p_ad.png')
        R['ad skip disabled']=await pg.is_disabled('#ask')
        R['achievements']=await pg.evaluate("Object.keys(ach)")
        print('\n'.join(f'{k}: {v}' for k,v in R.items()));print('ERRORS',errs)
        await b.close()
asyncio.run(main())
