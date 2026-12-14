import struct
class Dol:
    def __init__(self,path):
        self.d=bytearray(open(path,'rb').read())
        h=self.d[:0x100]
        self.offs=list(struct.unpack('>18I',h[0:72])); self.addrs=list(struct.unpack('>18I',h[0x48:0x90])); self.sizes=list(struct.unpack('>18I',h[0x90:0xd8]))
        self.bss=struct.unpack('>3I',h[0xd8:0xe4])
    def va2off(self,a):
        for o,va,s in zip(self.offs,self.addrs,self.sizes):
            if s and va<=a<va+s: return o+a-va
        raise KeyError(hex(a))
    def read(self,a,n): o=self.va2off(a); return bytes(self.d[o:o+n])
    def write(self,a,b):
        o=self.va2off(a); assert self.va2off(a+len(b)-1)==o+len(b)-1; self.d[o:o+len(b)]=b
    def u32(self,a): return struct.unpack('>I',self.read(a,4))[0]
    def w32(self,a,v): self.write(a,struct.pack('>I',v&0xffffffff))
    def add_data_section(self,va,data):
        data=bytes(data)+b'\0'*((-len(data))%32)
        for i in range(7,18):
            if self.sizes[i]==0:
                off=(len(self.d)+31)&~31; self.d+=b'\0'*(off-len(self.d))+data
                self.offs[i]=off; self.addrs[i]=va; self.sizes[i]=len(data); break
        else: raise Exception('no free section')
        self._hdr(); return len(data)
    def _hdr(self):
        self.d[0:72]=struct.pack('>18I',*self.offs); self.d[0x48:0x90]=struct.pack('>18I',*self.addrs); self.d[0x90:0xd8]=struct.pack('>18I',*self.sizes)
    def save(self,p): open(p,'wb').write(self.d)
