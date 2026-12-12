"""Builds index.html from knob_runner.src.html + the translations. Run: python3 src/build.py

i18n/fr.json, it.json, de.json, ar.json   the main translation sets (English text -> local text)
i18n/overrides.json                        hand fixes on top of the main sets
i18n/extra_*.json                          strings added later, one file per feature, shaped
                                           {"fr":{"English text":"..."},"it":{...},"de":{...},"ar":{...}}
The build FAILS if a string in an extra_*.json file is missing in any language,
or if its {} placeholders don't match the English text.
"""
import glob, json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
LANGS = ['fr', 'it', 'de', 'ar']
def load(*p):
    return json.load(open(os.path.join(H, *p), encoding='utf-8'))
s = open(os.path.join(H, 'knob_runner.src.html'), encoding='utf-8').read()
keys = set(load('i18n', 'source.json')['strings'])
ov = load('i18n', 'overrides.json')
data = {}
for l in LANGS:
    data[l] = {k: v for k, v in load('i18n', l + '.json').items() if k in keys and isinstance(v, str) and v.strip()}
    data[l].update(ov.get(l, {}))
bad = []
for f in sorted(glob.glob(os.path.join(H, 'i18n', 'extra_*.json'))):
    ex, name = json.load(open(f, encoding='utf-8')), os.path.basename(f)
    for k in sorted(set().union(*[set(ex.get(l, {})) for l in LANGS])):
        for l in LANGS:
            v = ex.get(l, {}).get(k)
            if not isinstance(v, str) or not v.strip():
                bad.append(f'{name}: "{k}" has no {l} text')
            elif v.count('{}') != k.count('{}'):
                bad.append(f'{name}: "{k}" ({l}) has the wrong number of {{}}')
    for l in LANGS:
        data[l].update(ex.get(l, {}))
if bad:
    print('BUILD FAILED\n' + '\n'.join(bad))
    sys.exit(1)
blob = json.dumps(data, ensure_ascii=False, separators=(',', ':'))[1:-1].replace('</', '<\\/')
open(os.path.join(H, '..', 'index.html'), 'w', encoding='utf-8').write(s.replace('/*I18N_DATA*/', blob))
print('built index.html', {k: len(v) for k, v in data.items()})
