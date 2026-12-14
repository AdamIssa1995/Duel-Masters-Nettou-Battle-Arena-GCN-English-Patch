import struct,sys
def parse(path):
    d=open(path,'rb').read()
    u=lambda o:struct.unpack('>I',d[o:o+4])[0]
    mid=u(0); nsec=u(0xc); secoff=u(0x10)
    secs=[]
    for i in range(nsec):
        o=u(secoff+i*8); l=u(secoff+i*8+4); secs.append((o&~1,l,o&1))
    impoff=u(0x28); impsize=u(0x2c)
    imps=[]
    for i in range(impsize//8):
        m=u(impoff+i*8); ro=u(impoff+i*8+4); imps.append((m,ro))
    relocs=[]
    for m,ro in imps:
        o=ro; cur=0; sec=None
        while True:
            off,typ,s,add=struct.unpack('>HBBI',d[o:o+8]); o+=8
            if typ==203: break
            if typ==202: sec=s; cur=0; continue
            cur+=off
            if typ==201: continue
            relocs.append((m,sec,cur,typ,s,add))
    return d,mid,secs,relocs
if __name__=='__main__':
    d,mid,secs,rel=parse(sys.argv[1])
    print('module',mid); 
    for i,s in enumerate(secs): print(i,hex(s[0]),hex(s[1]),'exec' if s[2] else '')
    print(len(rel),'relocs')
