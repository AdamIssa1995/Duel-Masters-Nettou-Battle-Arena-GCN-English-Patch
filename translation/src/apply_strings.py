import os as _os, sys as _sys; _sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..', 'tools')); import paths
import json,sys
sys.path.insert(0,'.')
import strings_a,strings_b
P=paths.SCRIPT_EN
s=json.load(open(P)); d={**strings_a.S,**strings_b.S}
for i,x in enumerate(s['strings']):
    if i in d: x['en']=d[i]
json.dump(s,open(P,'w'),ensure_ascii=False,indent=1); print('applied',len(d))
