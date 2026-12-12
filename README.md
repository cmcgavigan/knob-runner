# Knob Runner

A crude, NSFW take on the no-internet dinosaur game. Pucifer, the hard-as-nails tardigrade, legs it across a building site.

**Play:** https://cmcgavigan.github.io/knob-runner/

Space / up / tap to jump, down / hold to duck, jump again mid-air to fart-jump. English, French, Italian, German and Arabic.

## Working on it

- `src/knob_runner.src.html` is the game. Edit this, never `index.html`.
- `src/i18n/` holds the translations. New strings go in an `extra_<feature>.json` file with all four languages.
- `python3 src/build.py` writes `index.html`, the file GitHub Pages serves. It fails if a new string is missing a language.
- `bash tests/check.sh` builds, checks the JavaScript and runs every test in all five languages. It must print `ALL PASS` before a push.
- `tools/make_share_art.py` redraws the link-preview picture and the icons.
- `docs/plans/` holds the written plans.

Needs Python 3 with Playwright (Chromium) and Pillow, and Node for the syntax check. All music is generated live in the browser.
