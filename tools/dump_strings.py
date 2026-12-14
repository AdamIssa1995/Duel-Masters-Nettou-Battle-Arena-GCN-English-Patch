"""Find every display string referenced by code/data via relocations (main.elf and RELs)."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import paths
import sys,struct,subprocess,json
pass; import rel as relmod
SRC=paths.EXTRACTED+'/files'
def is_text(b):
    if not b: return False
    i=0; jp=0
    while i<len(b):
        c=b[i]
        if 0x20<=c<0x7f: i+=1; continue
        if c in (0x0a,): i+=1; continue
        if (0x81<=c<=0x84 or 0x88<=c<=0x9f or 0xe0<=c<=0xea) and i+1<len(b) and 0x40<=b[i+1]<=0xfc and b[i+1]!=0x7f:
            jp+=1; i+=2; continue
        return False
    asc=len(b)-2*jp
    if not (jp>=2 or (jp==1 and asc==0)): return False
    try: s=b.decode('cp932')
    except: return False
    if not any(ord(c)>0x7f for c in s): return False
    if any(ord(c)<0x20 and c not in '\n' for c in s): return False
    return True
def strings_at(data, base, targets):
    out={}
    for t in sorted(set(targets)):
        o=t-base
        if not (0<=o<len(data)): continue
        e=data.find(b'\0',o)
        if e<0 or e-o>2000: continue
        b=data[o:e]
        if is_text(b): out[t]=b.decode('cp932')
    return out
res={}
# main.elf: use .rela sections
elf=open(SRC+'/main.elf','rb').read()
r=subprocess.run(['readelf','-rW',SRC+'/main.elf'],capture_output=True,text=True).stdout
targets=[]
for l in r.splitlines():
    p=l.split()
    if len(p)>=5 and p[2].startswith('R_PPC_') and 'ADDR' in p[2]:
        try:
            symval=int(p[3],16); add=int(p[-1],16) if p[-2]=='+' else 0
            targets.append(symval+add)
        except: pass
# map vaddr -> file for data/rodata/sdata
secs=[(0x8009b2c0,0x098340,0x1328),(0x8009c600,0x099680,0x5b880),(0x801a8ee0,0x0f4f00,0x1a2),(0x801a9880,0x0f50c0,0x69c)]
main={}
for va,fo,sz in secs:
    main.update(strings_at(elf[fo:fo+sz],va,targets))
res['main']={hex(k):v for k,v in main.items()}
for m in ['menu','battle']:
    d,mid,secs_,rels=relmod.parse(f'{SRC}/{m}.rel')
    t=[]
    for (mm,sec,off,typ,s,add) in rels:
        if mm==mid and secs_[s][1] and not secs_[s][2]:
            t.append((s,add))
    found={}
    for s in set(x[0] for x in t):
        so,sl,_=secs_[s]
        st=strings_at(d[so:so+sl],0,[a for ss,a in t if ss==s])
        for a,v in st.items(): found[hex(so+a)]=v
    res[m]=found
for k,v in res.items(): print(k,len(v),'strings',sum(len(x) for x in v.values()),'chars')
json.dump(res,open(paths.WORK+'/strings_reloc.json','w'),ensure_ascii=False,indent=0)
