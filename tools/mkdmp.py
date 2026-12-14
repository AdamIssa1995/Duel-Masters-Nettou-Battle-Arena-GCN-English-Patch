"""Make a DMPATCH1 diff: python3 mkdmp.py orig new out.dmp"""
import sys, struct, numpy as np
a=np.fromfile(sys.argv[1],np.uint8); b=np.fromfile(sys.argv[2],np.uint8)
assert len(a)==len(b)
d=np.flatnonzero(a!=b)
recs=[]
if len(d):
    gap=64; s=d[0]; e=d[0]
    for x in d[1:]:
        if x-e>gap: recs.append((s,e+1)); s=x
        e=x
    recs.append((s,e+1))
with open(sys.argv[3],'wb') as f:
    f.write(b'DMPATCH1')
    for s,e in recs: f.write(struct.pack('<II',s,e-s)); f.write(b[s:e].tobytes())
print(len(recs),'records',sum(e-s for s,e in recs),'bytes')
