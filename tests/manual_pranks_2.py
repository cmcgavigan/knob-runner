import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();pg=await b.new_page(viewport={'width':1000,'height':560})
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
        await pg.goto('file://'+__import__('os').path.abspath(__import__('os').path.join(__import__('os').path.dirname(__file__),'..','index.html')));await pg.evaluate("localStorage.clear();localStorage.setItem('knobRunnerLang','en')");await pg.reload()
        await pg.wait_for_timeout(5300)
        if await pg.evaluate("mdOpen()"):await pg.evaluate("closeMd()")   # fake update may have popped
        R={}
        await pg.keyboard.press('Space');await pg.wait_for_timeout(400)
        R['captcha on first run']=await pg.evaluate("mdOpen()&&!!$('cap')");await pg.screenshot(path='/tmp/q_captcha.png')
        await pg.click('#cap',position={'x':40,'y':40});await pg.click('#capv');await pg.wait_for_timeout(200);R['captcha 1st']=await pg.inner_text('#capm')
        await pg.click('#capv');await pg.wait_for_timeout(1800);R['captcha passed, run started']=await pg.evaluate("state")
        # fart combo launch
        await pg.evaluate("craic=1e9;spawnIn=1e9;obs=[]")
        for i in range(3):
            await pg.evaluate("p.y=0;p.onGround=true");await pg.keyboard.press('Space');await pg.wait_for_timeout(150);await pg.keyboard.press('Space');await pg.wait_for_timeout(1700 if i==2 else 1200)
            if i==2:R['launch line']=await pg.evaluate("bubble&&bubble.text")
        await pg.wait_for_timeout(1500);R['landing line']=await pg.evaluate("bubble&&bubble.text")
        # tower topple
        await pg.evaluate("Math._r=Math.random;Math.random=()=>0.05;obs=[{type:'tower',x:400,y:GROUND-140,w:44,h:140,vx:0}];speed=6")
        await pg.wait_for_timeout(500);await pg.evaluate("Math.random=Math._r");await pg.screenshot(path='/tmp/q_timber.png')
        await pg.wait_for_timeout(700);R['tower became pile']=await pg.evaluate("obs.map(o=>o.type+(o.n||''))")
        # cloud rain
        cl=await pg.evaluate("(()=>{const r=c.getBoundingClientRect(),q=clouds[0];return{x:r.left+(q.x+15)/800*r.width,y:r.top+(q.y-4)/240*r.height}})()")
        await pg.mouse.click(cl['x'],cl['y']);await pg.wait_for_timeout(400);R['rain']=await pg.evaluate("!!rain");await pg.screenshot(path='/tmp/q_rain.png')
        # dessie, streaker, lag, vatican
        await pg.keyboard.type('pucifer');await pg.evaluate("pauseT=0");await pg.wait_for_timeout(1200);await pg.screenshot(path='/tmp/q_dessie.png');R['pucifer walking']=await pg.evaluate("walkers.some(w=>w.type==='pucifer')")
        await pg.evaluate("scoreF=705;score=705;nightSeen=-1");await pg.wait_for_timeout(300);await pg.screenshot(path='/tmp/q_streak.png');R['streaker']=await pg.evaluate("walkers.some(w=>w.type==='streak')")
        await pg.evaluate("lagT=60;note('Connection slow','Someone in the house is downloading porn.')");d0=await pg.evaluate("dist");await pg.wait_for_timeout(500)
        R['lag froze']=abs(await pg.evaluate("dist")-d0)<1;await pg.screenshot(path='/tmp/q_lag.png')
        R['vatican shown']=await pg.evaluate("vatDone")
        # ghost on 7th death, cookie on 10th
        await pg.evaluate("craic=0")
        for n in range(1,11):
            await pg.evaluate("if(state!=='run'){entry=null;closeMd&&mdOpen()&&closeMd();$('fk').classList.remove('on');record=null;reset()}scoreF=1;score=1;board=[{n:'A',s:900},{n:'B',s:800},{n:'C',s:700}];Math._r=Math.random;Math.random=()=>0.9;die('boob');Math.random=Math._r")
            await pg.wait_for_timeout(1100 if n in (7,10) else 150)
            if n==7:R['ghost on 7th']=await pg.evaluate("!!ghost");await pg.screenshot(path='/tmp/q_ghost.png')
            if n==10:R['cookie on 10th']=await pg.evaluate("mdOpen()&&!!$('ck2')");await pg.screenshot(path='/tmp/q_cookie.png')
            if n<10:await pg.evaluate("mdOpen()&&closeMd()")
        await pg.click('#ck2');await pg.wait_for_timeout(1200)
        # mammy row
        await pg.evaluate("localStorage.setItem('knobRunnerMammy','1')");await pg.wait_for_timeout(200);await pg.screenshot(path='/tmp/q_mammy.png')
        # share, pro, update
        await pg.evaluate("ghost=null");await pg.click('#ui button[data-a="share"]');await pg.wait_for_timeout(6000);R['share ends']=await pg.inner_text('#sh4');await pg.screenshot(path='/tmp/q_share.png');await pg.click('#sh4 button')
        await pg.click('#ui button[data-a="pro"]');await pg.click('#pb');await pg.wait_for_timeout(1700);R['pro']=await pg.inner_text('#pm');await pg.screenshot(path='/tmp/q_pro.png');await pg.click('#pm button')
        await pg.evaluate("state='idle';pUpdate()");await pg.wait_for_timeout(4800);R['update notes']='Pucifer' in await pg.inner_text('#unotes');await pg.screenshot(path='/tmp/q_update.png');await pg.click('#unotes button')
        # spam
        await pg.evaluate("state='dead';deadAt=performance.now()+1e9")
        for i in range(9):await pg.keyboard.press('Space')
        R['spam line']=await pg.evaluate("bubble&&bubble.text")
        print('\n'.join(f'{k}: {v}' for k,v in R.items()));print('ERRORS',errs)
        await b.close()
asyncio.run(main())
