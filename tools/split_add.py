import struct,sys,os
p=sys.argv[1]; out=sys.argv[2]; d=open(p,'rb').read()
first=struct.unpack('>I',d[0:4])[0]
n=first//4
offs=list(struct.unpack('>%dI'%n,d[:first]))
# trim trailing zeros
while offs and offs[-1]==0: offs.pop()
print(p,'entries',len(offs),'first',hex(first),'last',hex(offs[-1]),'size',hex(len(d)))
os.makedirs(out,exist_ok=True)
mags={}
for i,o in enumerate(offs):
    e=offs[i+1] if i+1<len(offs) else len(d)
    chunk=d[o:e]
    open(f'{out}/{i:04d}.bin','wb').write(chunk)
    m=chunk[:4]; mags[m]=mags.get(m,0)+1
for m,c in sorted(mags.items(),key=lambda x:-x[1])[:20]: print(m,c)
