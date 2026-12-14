"""IPL ROM font (Yay0) decoder: width table + SJIS glyph index mapping, used to measure English text."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import paths
import struct
def yay0(d):
    assert d[:4]==b'Yay0'
    size,lo,co=struct.unpack('>III',d[4:16]); mo=16
    out=bytearray(); bits=0; nb=0
    while len(out)<size:
        if nb==0: bits=struct.unpack('>I',d[mo:mo+4])[0]; mo+=4; nb=32
        if bits&0x80000000: out.append(d[co]); co+=1
        else:
            v=struct.unpack('>H',d[lo:lo+2])[0]; lo+=2
            dist=(v&0xfff)+1; n=v>>12
            if n==0: n=d[co]+18; co+=1
            else: n+=2
            for _ in range(n): out.append(out[-dist])
        bits=(bits<<1)&0xffffffff; nb-=1
    return bytes(out)
class Font:
    def __init__(self,path):
        f=yay0(open(path,'rb').read()); self.raw=f
        h=struct.unpack('>10HI6HII',f[:44])
        (self.type,self.first,self.last,self.inval,self.ascent,self.descent,self.width,self.leading,self.cellw,self.cellh,
         self.sheetsize,self.sheetfmt,self.cols,self.rows,self.sw,self.sh,self.wtab,self.sheetimg,self.fullsize)=h
        self.widths=f[self.wtab:]
    def glyph_index_ascii(self,c):
        return c-self.first if self.first<=c<=self.last else None
    def code(self,ch):
        """SJIS font glyph index for a single char (subset: ASCII via HankakuToCode is equal to (c-0x20) in SDK tables)."""
        b=ch.encode('cp932')
        if len(b)==1: return HANKAKU.get(b[0])
        return zenkaku(b[0],b[1])
    def char_width(self,ch):
        i=self.code(ch)
        if i is None: return self.width
        return self.widths[i]

ELF=paths.EXTRACTED+'/files/main.elf'
_e=open(ELF,'rb').read(); _off=lambda a:a-0x8009c600+0x99680
_H=struct.unpack('>192H',_e[_off(0x800f0120):_off(0x800f0120)+0x180])
_Z=struct.unpack('>%dH'%(0x98a//2),_e[_off(0x800f02a0):_off(0x800f02a0)+0x98a])
HANKAKU={c:_H[c-0x20] for c in range(0x20,0xe0)}
def zenkaku(a,b):
    code=(a<<8)|b
    lo=b; idx=lo-0x40
    if not(0x40<=lo<=0xfc) or lo==0x7f: return 0
    if idx>=0x40: idx-=1
    if 0x889e<code<=0x9872:
        return (a-0x88)*188+idx+702
    if 0x8140<=code<0x879e+0:
        i=(a-0x81)*188+idx
        return _Z[i] if i<len(_Z) else 0
    return 0
def text_width(font,s,size=None):
    w=sum(font.char_width(c) for c in s)
    return w if size is None else w*size/font.cellw
