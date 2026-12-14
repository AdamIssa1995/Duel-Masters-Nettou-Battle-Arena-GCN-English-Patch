"""Build the English xdelta for 'Duel Masters - Nettou! Battle Arena (Japan).iso' (1,459,978,240 bytes).
usage: mkisopatch.py <build dir with sys/main.dol files/*.rel> <orig add00dat.bin> <new add00dat.bin> <orig sys dir> <out.xdelta>"""
import sys,struct,numpy as np,os
sys.path.insert(0,os.path.dirname(__file__)); import mkxdelta
bd,a0,a1,sysd,out=sys.argv[1:6]
ISO=1459978240
boot=bytearray(open(sysd+'/boot.bin','rb').read()); fst=bytearray(open(sysd+'/fst.bin','rb').read())
DOL,FSTOFF,FSTSZ=struct.unpack('>III',boot[0x420:0x42c])
dol=open(bd+'/sys/main.dol','rb').read()
W=[(DOL,dol)]
n=struct.unpack('>I',fst[8:12])[0]; st=n*12; ent={}
for i in range(1,n):
    no=struct.unpack('>I',b'\0'+fst[i*12+1:i*12+4])[0]; nm=fst[st+no:fst.index(b'\0',st+no)].decode()
    ent[nm]=i
def setf(nm,off,size): i=ent[nm]; fst[i*12+4:i*12+12]=struct.pack('>II',off,size)
def getf(nm): i=ent[nm]; return struct.unpack('>II',fst[i*12+4:i*12+12])
first=min(getf(k)[0] for k in ent if fst[ent[k]*12]==0)
cur=(DOL+len(dol)+0x7fff)&~0x7fff
newfst=cur; cur+=0x8000
for nm in ('menu.rel','battle.rel'):
    b=open(bd+'/files/'+nm,'rb').read(); o,s=getf(nm)
    if len(b)<=s: W.append((o,b)); setf(nm,o,len(b))
    else: W.append((cur,b)); setf(nm,cur,len(b)); cur=(cur+len(b)+0x7fff)&~0x7fff
assert cur<first, (hex(cur),hex(first))
boot[0x424:0x428]=struct.pack('>I',newfst)
W+=[(0,bytes(boot)),(newfst,bytes(fst))]
# add00 changes
ao=getf('add00dat.bin')[0]
x=np.memmap(a0,np.uint8,'r'); y=np.memmap(a1,np.uint8,'r'); assert len(x)==len(y)
d=np.flatnonzero(x!=y)
if len(d):
    br=np.flatnonzero(np.diff(d)>64); starts=np.r_[d[0],d[br+1]]; ends=np.r_[d[br],d[-1]]+1
    for s,e in zip(starts,ends): W.append((ao+int(s),bytes(y[s:e])))
mkxdelta.write(out,ISO,W)
if os.environ.get('DMP'):   # same writes as a DMPATCH1 file, for applying on the device without xdelta
    with open(os.environ['DMP'],'wb') as f:
        f.write(b'DMPATCH1')
        for o,b in sorted(W,key=lambda w:w[0]): f.write(struct.pack('<II',o,len(b))); f.write(b)
print('writes',len(W),'dol end',hex(DOL+len(dol)),'fst at',hex(newfst),'menu.rel',[hex(v) for v in getf('menu.rel')],'battle.rel',[hex(v) for v in getf('battle.rel')],'patch bytes',os.path.getsize(out))
