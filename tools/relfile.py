"""Read/modify/write relocation tables of GameCube REL modules."""
import struct
class Rel:
    def __init__(self,data):
        self.d=bytearray(data); d=self.d
        u=lambda o:struct.unpack('>I',d[o:o+4])[0]; self.u=u
        self.mid=u(0); nsec=u(0xc); so=u(0x10)
        self.secs=[(u(so+i*8)&~1,u(so+i*8+4),u(so+i*8)&1) for i in range(nsec)]
        self.relOff=u(0x24); self.impOff=u(0x28); self.impSize=u(0x2c)
        self.imps=[]  # list of [module, relocs]; reloc=(srcsec,offset,type,tgtsec,addend)
        for i in range(self.impSize//8):
            m=u(self.impOff+i*8); o=u(self.impOff+i*8+4); rl=[]; cur=0; sec=None
            while True:
                off,typ,s,add=struct.unpack('>HBBI',d[o:o+8]); o+=8
                if typ==203: break
                if typ==202: sec=s; cur=0; continue
                cur+=off
                if typ==201: continue
                rl.append([sec,cur,typ,s,add])
            self.imps.append([m,rl])
    def retarget_to_main(self,tsec,tadd,newabs):
        """Point every self-module reloc that targets (tsec,tadd) at absolute address newabs in module 0."""
        selfl=[x for x in self.imps if x[0]==self.mid][0][1]; main=[x for x in self.imps if x[0]==0][0][1]
        moved=[r for r in selfl if r[3]==tsec and r[4]==tadd]
        for r in moved:
            selfl.remove(r); main.append([r[0],r[1],r[2],0,newabs])
        return len(moved)
    def build(self):
        out=bytearray(); offs=[]
        for m,rl in self.imps:
            offs.append(self.relOff+len(out))
            rl=sorted(rl,key=lambda r:(r[0],r[1])); cursec=None; cur=0
            for sec,off,typ,s,add in rl:
                if sec!=cursec: out+=struct.pack('>HBBI',0,202,sec,0); cursec=sec; cur=0
                delta=off-cur
                while delta>0xffff: out+=struct.pack('>HBBI',0xffff,201,0,0); delta-=0xffff
                out+=struct.pack('>HBBI',delta,typ,s,add); cur=off
            out+=struct.pack('>HBBI',0,203,0,0)
        d=self.d[:self.relOff]+out
        for i,(m,_) in enumerate(self.imps): d[self.impOff+i*8:self.impOff+i*8+8]=struct.pack('>II',m,offs[i])
        return bytes(d)
