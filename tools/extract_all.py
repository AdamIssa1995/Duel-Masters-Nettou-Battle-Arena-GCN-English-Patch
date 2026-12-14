"""Extract all translatable Japanese text into one JSON script file."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import paths
import sys,struct,subprocess,json,re
pass; pass
SRC=paths.EXTRACTED+'/files'
OUT=sys.argv[1]
elf=open(SRC+'/main.elf','rb').read()
off=lambda a:a-0x8009c600+0x99680
def render(b):
    s='';i=0
    while i<len(b):
        c=b[i]
        if c>=0x80 and not (0xa0<=c<0xe0): s+=b[i:i+2].decode('cp932','replace'); i+=2
        elif 0x20<=c<0x7f: s+=chr(c); i+=1
        else: s+='{%02x}'%c; i+=1
    return s
script={'cards':[],'messages':[],'characters':[],'strings':[]}
# cards
cb=off(0x8009d458); cd=elf[cb:cb+0x24708]
F=['number','name','text','flavor','short_name']
for i in range(306):
    ptrs=struct.unpack('>5I',cd[i*0x104:i*0x104+20])
    rec={'id':i}
    for f,p in zip(F,ptrs): rec[f]={'jp':cd[p:cd.index(b'\0',p)].decode('cp932'),'en':''}
    script['cards'].append(rec)
# messages
nm=subprocess.run(['nm','-n','-S',SRC+'/main.elf'],capture_output=True,text=True).stdout
for l in nm.splitlines():
    p=l.split()
    if len(p)==4 and p[3].startswith('mesgCtrlData') and p[3]!='mesgCtrlDataHeader':
        a=int(p[0],16); n=int(p[1],16); b=elf[off(a):off(a)+n].rstrip(b'\0')
        script['messages'].append({'id':p[3][12:],'addr':hex(a),'size':n,'jp':render(b),'en':''})
# characters
d=elf[off(0x800e7d30):off(0x800e7d30)+0x594]
for i in range(17):
    r=d[i*0x54:(i+1)*0x54]
    script['characters'].append({'id':i,'name':{'jp':r[:0x15].split(b'\0')[0].decode('cp932'),'en':''},
        'nick':{'jp':r[0x15:0x2a].split(b'\0')[0].decode('cp932'),'en':''}})
# loose strings
import dump_strings  # noqa (runs and writes strings_reloc.json)
rs=json.load(open(paths.WORK+'/strings_reloc.json'))
for mod,items in rs.items():
    for a,v in items.items():
        if v.strip('　')=='' : continue
        script['strings'].append({'file':mod,'addr':a,'bytes':len(v.encode('cp932')),'jp':v,'en':''})
json.dump(script,open(OUT,'w'),ensure_ascii=False,indent=1)
tot=lambda xs:sum(len(x) for x in xs)
print('cards',len(script['cards']),'messages',len(script['messages']),'chars',len(script['characters']),'strings',len(script['strings']))
