"""Builds index.html from knob_runner.src.html + i18n/*.json. Run: python src/build.py"""
import json,os
H=os.path.dirname(os.path.abspath(__file__))
s=open(os.path.join(H,'knob_runner.src.html'),encoding='utf-8').read()
keys=set(json.load(open(os.path.join(H,'i18n','source.json'),encoding='utf-8'))['strings'])
ex=json.load(open(os.path.join(H,'i18n','extra.json'),encoding='utf-8'))
data={}
for l in ['fr','it','de','ar']:
    d=json.load(open(os.path.join(H,'i18n',l+'.json'),encoding='utf-8'))
    data[l]={k:v for k,v in d.items() if k in keys and isinstance(v,str) and v.strip()};data[l].update(ex.get(l,{}))
blob=json.dumps(data,ensure_ascii=False,separators=(',',':'))[1:-1].replace('</','<\\/')
open(os.path.join(H,'..','index.html'),'w',encoding='utf-8').write(s.replace('/*I18N_DATA*/',blob))
print({k:len(v) for k,v in data.items()})
