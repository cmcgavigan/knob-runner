# Knob Runner: Ten-Minute Improvements Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make Knob Runner sharp on phones, better to share, playable offline and free of two runtime bugs, without changing how it plays.

**Architecture:** The game is one HTML file. The source of truth is `src/knob_runner.src.html`. `python3 src/build.py` merges the translations into it and writes `index.html`, which GitHub Pages serves from `main`. The four tasks are independent. Each runs on its own branch in its own git worktree and edits a different region of the source, so the branches merge without conflicts. A lead model merges, runs the full check and pushes.

**Tech Stack:** Vanilla JavaScript, canvas 2D, Web Audio. Tests: Python 3 + Playwright (Chromium) + Pillow, `node --check`.

**Spec:** The Findings section below (code review of `main` at `3fae2b0`, 12 Dec 2026).

| Task | What | Model | Branch | Worktree |
|---|---|---|---|---|
| 1 | Sharp canvas on phones | Sonnet | `task/hidpi` | `/home/claude/kr-wt/hidpi` |
| 2 | Two runtime fixes | Haiku | `task/runtime-fixes` | `/home/claude/kr-wt/runtime-fixes` |
| 3 | Share kit: link preview, icon, offline play | Sonnet | `task/share-kit` | `/home/claude/kr-wt/share-kit` |
| 4 | "Slag a mate" challenge link | Sonnet | `task/challenge` | `/home/claude/kr-wt/challenge` |

## Findings

1. **Blurry on phones.** The canvas backing store is fixed at 800×240 (`c.width=W;c.height=H`) but is displayed at `min(100vw,1000px)`. An iPhone in landscape is about 844 CSS pixels wide at 3 device pixels each, so every game pixel is stretched about 3.2×.
2. **Button rewritten every frame in translated languages.** `ui()` runs every frame and does `if($('lgb').textContent!==lt)$('lgb').textContent=lt`, where `lt` is the English label. In fr/it/de/ar the button holds translated text, so the test is always true: the text is rewritten and re-translated about 60 times a second.
3. **Tab away.** When the tab is hidden nothing pauses. On a desktop the music timer is throttled in a hidden tab and the tune stutters on in the background. On return the run carries on instantly and the player usually dies.
4. **Sharing.** The page has no Open Graph tags, so a pasted link shows no preview card. It has no icon and no manifest. It also needs a connection, although it parodies the no-internet dinosaur game.
5. **Friends.** The Hall of Shame lives on one device. A score carried in the link is the smallest thing that gives mates something to beat, with no server. This one is a new feature, not a fix.

## Global Constraints

- Work only in your own worktree and branch. Do not push. Do not merge.
- Edit only: `src/knob_runner.src.html` (only the regions your task names), the new files your task names, and your own `src/i18n/extra_<name>.json`.
- `index.html` is build output. Rebuild it with `python3 src/build.py` to test, but do not commit it: run `git checkout index.html` before committing. The lead rebuilds it after merging.
- Player-visible text is written in English in the code, in the game's voice (Irish builder, crude, short). Canvas `fillText`/`measureText` and all DOM text are translated automatically by `tr()` when drawn. Text handed to anything else (for example `navigator.share`) must go through `tr(...)` by hand.
- Every new player-visible string needs all four languages (fr, it, de, ar) in your `extra_<name>.json`, shaped `{"fr":{"English text":"..."},"it":{...},"de":{...},"ar":{...}}`. Text with a number or name in it uses `{}` in the key (`"TO BEAT: {}"`) and the same number of `{}` in every language. The build fails if a language is missing or the `{}` count differs.
- Localise, do not translate: rewrite each joke so it lands for a native speaker. No slurs against real groups in any language. Arabic: colloquial, Arabic script, no religious words used as swearing, no insults about mothers, no Latin letters in canvas text.
- No new libraries, no network calls other than the service worker's own fetches, no analytics, no brand logos, nothing copyrighted.
- Do not change how the game plays: speeds, hitboxes, spawn timing and scoring stay as they are.
- Code style: compact vanilla JS like the rest of the file, one section banner comment per new block, no other comments.
- Commit with `git -c user.name="Cormac McGavigan" -c user.email="cmcgavigan@users.noreply.github.com" commit`.
- Done means: your new `tests/test_<name>.py` passes, `bash tests/check.sh` prints `ALL PASS`, and the work is committed on your branch. `check.sh` takes about a minute and four agents share two CPU cores, so run it once at the end and once more only if you had to fix something.
- If the code does not match what this plan says (an anchor line is missing, a named function does not exist), stop and report that. Do not improvise around it.

## Test Conventions

- One file per task, `tests/test_<name>.py`, run as `python3 tests/test_<name>.py`. It prints `PASS <check>` or `FAIL <check>: <why>` per check and exits 1 if anything failed. `tests/check.sh` runs every `tests/test_*.py`.
- Page under test: `file://` + the absolute path of `../index.html`. Rebuild first.
- Collect `pageerror` events. Any page error fails the test.
- Skip the first-run popups: after the first load set `localStorage.knobRunnerCaptcha='1'` and `localStorage.knobRunnerLang='<lang>'`, reload, wait for `typeof state!=='undefined'&&state!=='loading'`, then run `mdOpen()&&closeMd()`.
- Game variables are top-level `let`/`const` bindings. Read them by bare name in `page.evaluate` (`state`, `score`, `dist`), never as `window.state`.
- Safe run: press Space, then `obs=[];spawnIn=1e9` so nothing spawns.
- Die without popups: `board=[{n:'Mike Hunt',s:900},{n:'Ben Dover',s:800},{n:'Moist Gerald',s:700}];Math.random=()=>.99;scoreF=6;score=6;die('boob')`.
- `tests/smoke.py` is the model to copy for structure.

## Review Focus

Each line is a condition no happy-path test hits. The owning task's test list includes it.

1. The phone rotates or the window resizes in the middle of a run: the picture must stay complete and sharp (Task 1, check D).
2. A challenge link arrives with junk in it (`?s=abc`, `?s=-5`, `?n=9999`, `?n=<script>`): the game loads as normal, shows no challenge and throws nothing (Task 4, check 2).
3. Service workers are missing or blocked (a `file://` open, a private tab, an embedded preview): the game loads and plays exactly as before (Task 3, check 4).
4. The tab is hidden while the player is on the start screen, the death screen or in a popup: no freeze is applied and nothing breaks (Task 2, check 4).
5. The share sheet is missing, or the player cancels it: no error, no stuck popup (Task 4, checks 5 and 6).

---

### Task 1: Sharp canvas on phones

**Files:**
- Modify: `src/knob_runner.src.html`: the canvas setup (the statement `c.width=W;c.height=H;` and the `const off=...` line after it), the first statement of `draw()`, and the acid block and ether block at the end of `draw()` (the only users of `off` and `ox`)
- Test: `tests/test_hidpi.py`

**Interfaces:**
- Produces: global `S` (number, 1 or 2: backing-store pixels per game pixel) and `fit(force)` (`force` optional number that pins `S`; used by tests).

**Decisions:**
- `S` is only ever 1 or 2. Whole numbers keep the 3-pixel acid strips free of seams, and a cap of 2 keeps the acid effect cheap on older phones. Without `force`, `S` is 2 when `c.clientWidth*(devicePixelRatio||1)/W > 1.4`, else 1.
- `fit(force)` returns early when nothing changes. Otherwise it sets `S`, `c.width=off.width=W*S` and `c.height=off.height=H*S`. It replaces the fixed sizing of `c` and `off`.
- `fit()` runs once at setup, on window `resize`, and from a `ResizeObserver` on `c` where that exists.
- `draw()` starts with `x.setTransform(S,0,0,S,0,0);`. All drawing code stays in 800×240 units.
- `ox` keeps the identity transform. Both blocks copy with `ox.clearRect(0,0,off.width,off.height);ox.drawImage(c,0,0);`.
- Acid strips read device pixels and draw game units: `x.drawImage(off,0,y*S,off.width,3*S,<same dx>,<same dy>,W,3)`.
- The ether flip draws with an explicit size: `x.drawImage(off,-W/2,0,W,H)`.
- CSS is not touched. The size on screen must not change.

- [ ] **Step 1: Write `tests/test_hidpi.py`** with these checks:
  - A. Viewport 844×390, `device_scale_factor=3`: `[c.width,c.height,S]` is `[1600,480,2]` and `Math.round(c.getBoundingClientRect().width)` is `844`.
  - B. Viewport 1000×560, scale 1: `[c.width,c.height,S]` is `[800,240,1]`.
  - C. Viewport 1000×560, scale 2: `[1600,480,2]`.
  - D. Same picture at both scales, in the context from A, for three scenes: idle; safe run with `fx.lsd=300`; safe run with `eth=0.4`. For each scene freeze the loop (`requestAnimationFrame=()=>0`, wait 100 ms, set the scene values after freezing), then `fit(1);draw();a=c.toDataURL()` and `fit(2);draw();b=c.toDataURL()`. In Python resize `b` to 800×240 (LANCZOS) and compute the mean absolute difference per channel against `a`.
  - E. After D, `fit()` with no argument gives `S===2` again.
- [ ] **Step 2: Run it.** Expected: FAIL, `fit is not defined`.
- [ ] **Step 3: Implement** per Decisions. Rebuild.
- [ ] **Step 4: Calibrate check D by mutation.** Record the three difference values with the correct code. Then break the ether line (`x.drawImage(off,-W/2,0)`) and, separately, the acid strip line (the old `x.drawImage(off,0,y,W,3,...)`), rebuild, and record the values for the affected scene. Set each scene's threshold midway between the correct value and the broken value, write all the numbers in a comment at the top of the test, restore the correct code and rebuild. If a mutation does not move its scene's value clearly (at least double), stop and report.
- [ ] **Step 5: Run** `python3 tests/test_hidpi.py` (all PASS), then `bash tests/check.sh`. Expected: `ALL PASS`.
- [ ] **Step 6: Commit** `src/knob_runner.src.html` and `tests/test_hidpi.py`.

---

### Task 2: Two runtime fixes

**Files:**
- Modify: `src/knob_runner.src.html`: one statement inside `function ui()` and the body of the existing `document.addEventListener('visibilitychange',...)` listener. Nothing else.
- Test: `tests/test_runtime_fixes.py`

**Decisions:**
- In `ui()`, replace `if($('lgb').textContent!==lt)$('lgb').textContent=lt;` with `const lb=$('lgb');if(lb.dataset.t!==lt){lb.dataset.t=lt;lb.textContent=lt}`. Leave the line that computes `lt` alone.
- In the `visibilitychange` listener, when the page becomes hidden also run `try{ac&&ac.suspend()}catch(e){}` before the existing `return`.
- When the page becomes visible again, first run `try{ac&&ac.resume()}catch(e){}` and `if(state==='run')pauseT=Math.max(pauseT,90);`, then the existing achievement and speech-bubble code unchanged. `pauseT` is the existing fake-pause timer: 90 frames freezes the run for 1.5 seconds.

- [ ] **Step 1: Write `tests/test_runtime_fixes.py`** with these checks:
  - 1. Language `fr`, start screen. Run `window.__mut=0;new MutationObserver(m=>__mut+=m.length).observe($('ui'),{childList:true,subtree:true,characterData:true})`. Wait 1000 ms. `__mut===0`. `$('lgb').textContent===tr('DARK MODE')` and that is not `'DARK MODE'`.
  - 2. Still `fr`: click `#lgb`. Within 300 ms `darkMode===true` and `$('lgb').textContent===tr('LIGHTS ON')`. Click again: `$('lgb').textContent===tr('DARK MODE')`.
  - 3. Language `en`, safe run. Run `audio();Object.defineProperty(document,'hidden',{configurable:true,get:()=>window.__hid===true})`. Hide: `__hid=true;document.dispatchEvent(new Event('visibilitychange'))`, wait 300 ms, `ac.state==='suspended'`. Return: `__hid=false;document.dispatchEvent(new Event('visibilitychange'))`, then at once `pauseT>=80&&state==='run'`. Take `d0=dist`. After 600 ms `dist===d0`. Then `dist>d0` within 15 seconds (use `wait_for_function`, the machine is shared and frames can run slow).
  - 4. Language `en`, start screen: hide then return gives `pauseT===0`. Death screen (the die recipe): hide then return gives `pauseT===0&&state==='dead'`.
  - 5. No page errors.
- [ ] **Step 2: Run it.** Expected: FAIL on checks 1 and 3.
- [ ] **Step 3: Implement** per Decisions. Rebuild.
- [ ] **Step 4: Run** `python3 tests/test_runtime_fixes.py` (all PASS), then `bash tests/check.sh`. Expected: `ALL PASS`.
- [ ] **Step 5: Commit** `src/knob_runner.src.html` and `tests/test_runtime_fixes.py`.

---

### Task 3: Share kit: link preview, icon, offline play

**Files:**
- Create at the repo root: `og.png`, `icon-180.png`, `icon-192.png`, `icon-512.png`, `manifest.webmanifest`, `sw.js`
- Create: `tools/make_share_art.py`, `src/i18n/extra_offline.json`, `tests/test_share_kit.py`
- Modify: `src/knob_runner.src.html` in two places only: new tags directly after the `<title>` line, and one new JS block inserted immediately before the line `/* ---------- language picker ---------- */`

**Interfaces:**
- Produces: `ACH.offline`, `offlineGag()`.

**Decisions:**
- Head tags, with these exact values:
  - `<meta name="description">` and `og:description`: `A tardigrade in a hard hat legs it across a building site. Crude, daft, 18+. Tap to play, sound on.`
  - `og:type` `website`, `og:site_name` `Knob Runner`, `og:title` `Knob Runner`, `og:url` `https://cmcgavigan.github.io/knob-runner/`
  - `og:image` `https://cmcgavigan.github.io/knob-runner/og.png` (absolute), `og:image:width` `1200`, `og:image:height` `630`, `twitter:card` `summary_large_image`
  - `<link rel="icon" type="image/png" href="icon-192.png">`, `<link rel="apple-touch-icon" href="icon-180.png">`, `<link rel="manifest" href="manifest.webmanifest">`
  - `apple-mobile-web-app-capable` `yes`, `mobile-web-app-capable` `yes`, `apple-mobile-web-app-title` `Knob Runner`, `theme-color` `#f7f7f7`
- Art is made by `tools/make_share_art.py` with Playwright from the built `index.html`, using the game's own `drawPlayer()` so Pucifer matches the game. The intro cards show how to draw him large: `x.save();x.translate(gx,gy);x.scale(2,2);x.translate(-(p.x+18),-GROUND);drawPlayer();x.restore()`.
  - `og.png`, 1200×630, at most 300 KB: background `#f7f7f7`, a ground line, Pucifer standing large on the left, `KNOB RUNNER` in bold monospace, a second line `starring Pucifer, the hard-as-nails tardigrade`, and a small `18+ · tap to play`. Nothing else: no obstacles, no nudity, no drugs. This image shows in chats before anyone taps.
  - Icons, 180, 192 and 512 square: solid background `#ffd84a`, no transparency, Pucifer standing, centred, 70 to 80 % of the height.
- `manifest.webmanifest`: `name` and `short_name` `Knob Runner`, `start_url` `./`, `scope` `./`, `display` `fullscreen`, `orientation` `landscape`, `background_color` and `theme_color` `#f7f7f7`, icons 192 and 512 with type `image/png`.
- `sw.js` is network-first, so players get the newest build whenever they are online. Cache name `kr-v1`. Install: cache `./` and call `skipWaiting()`. Activate: `clients.claim()`. Fetch, for same-origin GET requests only: try the network, store a copy of a good response, and on failure answer from the cache with `ignoreSearch:true`, falling back to the cached `./`. Nothing else.
- The JS block registers `sw.js` only when `'serviceWorker' in navigator` and the page is on `https:` or the host is `localhost` or `127.0.0.1`, inside `try/catch` with `.catch(()=>{})`.
- Offline gag, same block: `ACH.offline=["No Signal, No Shame","Played with no internet. Like the dinosaur before ye."]`. `offlineGag()`: if `state==='loading'` try again in 1 second; otherwise, if `!navigator.onLine` and the state is `idle` or `run`, `award('offline')` and `say("No internet? Sound. No witnesses.")`. Call it from `setTimeout(offlineGag,7000)` and from the window `offline` event.
- `extra_offline.json` holds the three new strings in four languages.

- [ ] **Step 1: Write `tests/test_share_kit.py`** with these checks:
  - 1. The six new files exist. The PNGs are exactly 1200×630, 180×180, 192×192 and 512×512. `og.png` is at most 300,000 bytes. No icon has a pixel with alpha below 255.
  - 2. `index.html` contains every head tag above with the exact values. `manifest.webmanifest` parses as JSON and has the fields above.
  - 3. Serve the repo root from Python's `http.server` on `127.0.0.1` with port 0 (pick the free port). Load the page, wait for `navigator.serviceWorker.ready`, reload once. Then `context.set_offline(True)` and reload: the page loads and reaches `state!=='loading'`. `/?s=5&n=1` also loads offline. Still offline, within 30 seconds (`wait_for_function`) `ach.offline` is truthy and `bubble&&bubble.text==='No internet? Sound. No witnesses.'`.
  - 4. `file://` load: no page errors and `ach.offline` stays undefined for 9 seconds.
  - 5. In each of fr, it, de, ar: `tr('No internet? Sound. No witnesses.')` differs from the English.
  - 6. No page errors.
- [ ] **Step 2: Run it.** Expected: FAIL on check 1.
- [ ] **Step 3: Write `tools/make_share_art.py`**, run it, and look at all four images yourself (Read tool). Pucifer must be whole, the right way up and not clipped.
- [ ] **Step 4: Add the head tags, `manifest.webmanifest`, `sw.js`, the JS block and `extra_offline.json`.** Rebuild.
- [ ] **Step 5: Run** `python3 tests/test_share_kit.py` (all PASS), then `bash tests/check.sh`. Expected: `ALL PASS`.
- [ ] **Step 6: Commit** everything listed under Files except `index.html`.

---

### Task 4: "Slag a mate" challenge link

**Files:**
- Modify: `src/knob_runner.src.html` in exactly five places:
  1. the `#ui` button row: add `<button data-a="slag" id="slb">SLAG A MATE</button>` after the `rvb` button
  2. the click-handler map (the line containing `({lang:()=>pLang(false),help:pHelp,`): add `slag:pSlag`
  3. `tickExtras2(raw)`: new first statement `slagUi();`
  4. `drawExtras2()`: new last statement `drawChallenge();`
  5. one new JS block inserted immediately before the line `/* ================= selfie mode: your face on Pucifer ================= */`
- Do not edit `ui()`, `die()`, `onDeath()`, `<head>`, or anything near `/* ---------- language picker ---------- */`.
- Create: `src/i18n/extra_challenge.json`, `tests/test_challenge.py`

**Interfaces:**
- Consumes (all exist): `NAMES` (array of rude names), `burst()` (one firework), `note(text,sub)` (banner), `say(text)`, `award(key)`, `ACH`, `centerText(s,y,size,cx)`, `openMd(html)`, `tr(s)`, `board`, `entry`, `score`, `state`.
- Produces: `challenge` (`null` or `{s:number,n:number,beaten:boolean}`), `myAlias()` (returns number), `pSlag()`, `slagUi()`, `drawChallenge()`, `ACH.chalSent`, `ACH.chalBeat`.

**Decisions:**
- Link format: `location.origin+location.pathname+'?s='+score+'&n='+myAlias()`. `s` is the score, `n` is an index into `NAMES`. The link never carries free text, so nobody can send a link with their own words or markup in it.
- `challenge` is parsed once at load with `URLSearchParams`. Both values must match `/^\d{1,5}$/`, `s` must be at least 1 and `n` must be below `NAMES.length`. Anything else gives `null`.
- `myAlias()`: a valid index stored in `localStorage.knobRunnerAlias`, or a random one that is stored on first use (in `try/catch`).
- `pSlag()`: build the link and `text=tr('I got '+score+' on Knob Runner. Beat that, ya gobshite.')`, then `award('chalSent')`. If `navigator.share` exists call `navigator.share({title:'Knob Runner',text,url}).catch(()=>{})`. Otherwise, if `navigator.clipboard` exists, `writeText(text+' '+url)` then `note('Link copied.',"Go ruin someone's evening.")`. If neither works, `openMd` with the heading `Copy this, ya luddite`, a read-only `<input id="slk">` whose value is set by property, and a `DONE` button that closes it.
- `slagUi()`: `$('slb').style.display=state==='dead'&&score>0?'':'none'`. It also does the beaten check: when `challenge` is set and not beaten, the state is `run` and `score>challenge.s`, set `beaten`, fire `burst()` three times 150 ms apart, `award('chalBeat')` and `say('Up yours, '+NAMES[challenge.n]+'!')`.
- `drawChallenge()`:
  - start screen with a challenge: `centerText(NAMES[challenge.n]+' got '+challenge.s+'. Beat it, ya gobshite.',156,13,cx)` where `cx` is 285 when the board shows (`board.length||entry`) and `W/2` otherwise
  - during a run with an unbeaten challenge: `'TO BEAT: '+challenge.s`, bold 11px, right-aligned at `(W-12,40)`, colour `INK`
- `ACH.chalSent=["Shit Stirrer","Sent a mate yer score. Stirring it."]`, `ACH.chalBeat=["Up Yours","Beat a mate's score. Now rub it in."]`.
- `extra_challenge.json` keys: `SLAG A MATE`, `I got {} on Knob Runner. Beat that, ya gobshite.`, `Link copied.`, `Go ruin someone's evening.`, `Copy this, ya luddite`, `DONE`, `{} got {}. Beat it, ya gobshite.`, `TO BEAT: {}`, `Up yours, {}!`, and the four achievement strings.

- [ ] **Step 1: Write `tests/test_challenge.py`** with these checks:
  - 1. `index.html?s=120&n=1`: `challenge.s===120&&challenge.n===1&&challenge.beaten===false`.
  - 2. Each of `?s=abc&n=1`, `?s=-5&n=1`, `?s=0&n=1`, `?s=120&n=9999`, `?s=1e9&n=1`, `?s=120`, `?n=1`, `?s=120&n=%3Cscript%3E`: `challenge===null`, no page errors.
  - 3. `?s=5&n=1`, safe run, then `scoreF=6`: within 5 seconds (`wait_for_function`) `challenge.beaten===true`, and at that moment `ach.chalBeat` is truthy and `bubble.text==='Up yours, Ben Dover!'`.
  - 4. Share sheet present: init script `navigator.share=d=>{window.__shared=d;return Promise.resolve()}`. Page opened with `?s=5&n=1`. On the start screen `getComputedStyle($('slb')).display==='none'`. After the die recipe, `#slb` is visible; click it. `__shared.url` ends with `?s=6&n=`+`localStorage.knobRunnerAlias`, contains exactly one `?`, and the alias is a whole number from 0 to `NAMES.length-1`. `__shared.text` contains `6`. `ach.chalSent` is truthy.
  - 5. Share sheet cancelled: `navigator.share=()=>Promise.reject(new DOMException('x','AbortError'))`. Click `#slb`: no page error, `mdOpen()===false`.
  - 6. No share sheet: init script sets `navigator.share` to `undefined` and `navigator.clipboard` to `{writeText:t=>{window.__clip=t;return Promise.resolve()}}` (both with `Object.defineProperty`). Click: `__clip` contains `?s=6&n=` and `notice.text==='Link copied.'`. With `navigator.clipboard` also `undefined`: `$('slk').value` contains `?s=6&n=`.
  - 7. In each of fr, it, de, ar: `tr('SLAG A MATE')!=='SLAG A MATE'`, `tr('TO BEAT: 120')!=='TO BEAT: 120'`, `tr('Ben Dover got 120. Beat it, ya gobshite.')` does not contain `gobshite`, and `tr('Up yours, Ben Dover!')` does not contain `Up yours`.
  - 8. No page errors.
- [ ] **Step 2: Run it.** Expected: FAIL, `challenge is not defined`.
- [ ] **Step 3: Implement** the five edits and `extra_challenge.json`. Rebuild.
- [ ] **Step 4: Run** `python3 tests/test_challenge.py` (all PASS), then `bash tests/check.sh`. Expected: `ALL PASS`.
- [ ] **Step 5: Commit** `src/knob_runner.src.html`, `src/i18n/extra_challenge.json` and `tests/test_challenge.py`.

---

## Integration (lead model)

- [ ] **Step 1: Review each branch.** Read the report. `git diff main...task/<name> --stat` must list only the files that task names. Read the source diff.
- [ ] **Step 2: Merge** into `main` one branch at a time with `git merge --no-ff`: `task/runtime-fixes`, `task/hidpi`, `task/share-kit`, `task/challenge`. A branch that fails review is left out. The others do not depend on it.
- [ ] **Step 3: Full check.** `bash tests/check.sh` must print `ALL PASS`. Then `python3 tests/manual_pranks_1.py` and `python3 tests/manual_pranks_2.py`: both must end with `ERRORS []`.
- [ ] **Step 4: Look at it.** `KR_SHOTS=/tmp/shots python3 tests/smoke.py en ar`, plus phone-size screenshots (844×390, scale 3) of the start screen, a run and the death screen.
- [ ] **Step 5: Commit the rebuilt `index.html` and push:** `git -c push.negotiate=true push -u origin main`.
- [ ] **Step 6: Check the live site** after about a minute: `https://cmcgavigan.github.io/knob-runner/manifest.webmanifest` returns the manifest and the page source contains `og:image`.
- [ ] **Step 7: Report** what shipped, what was left out and why, and what cannot be tested from here: the preview card in a real chat app, the home-screen icon on a real iPhone, and sharpness and speed on a real phone.
