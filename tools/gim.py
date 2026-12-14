"""GIMO model files in add00: texture chunk 0x0e (descriptors), 0x0f (palette offsets)."""
import struct, numpy as np, gctex
def chunks(d):
    out={}; o=8
    while o+8<=0xa0:
        t,c,off=struct.unpack('>HHI',d[o:o+8]); o+=8
        if t==0 and c==0 and off==0: continue
        out[t]=(c,off)
    return out
def textures(d):
    ch=chunks(d)
    if 0x0e not in ch: return []
    n,o=ch[0x0e]; pc,po=ch.get(0x0f,(0,0))
    pals=struct.unpack(f'>{pc}I',d[po:po+4*pc]) if pc else ()
    res=[]
    for i in range(n):
        off,fmt,np_,w,h=struct.unpack('>5I',d[o+i*20:o+i*20+20])
        res.append(dict(i=i,off=off,fmt=fmt,ncol=np_,w=w,h=h,pal=pals[i] if i<len(pals) else None,desc=o+i*20))
    return res
def decode_tex(d,t):
    pal=gctex.pal_rgba(d[t['pal']:t['pal']+2*t['ncol']])
    if t['ncol']<=16:
        pal=np.vstack([pal,np.zeros((16-len(pal),4),np.uint8)]); idx=gctex.ci4_idx(d[t['off']:],t['w'],t['h'])
    else:
        pal=np.vstack([pal,np.zeros((256-len(pal),4),np.uint8)]); idx=gctex.ci8_idx(d[t['off']:],t['w'],t['h'])
    return pal[idx]
def encode_tex(d,t,rgba):
    d=bytearray(d)
    pal=gctex.pal_rgba(bytes(d[t['pal']:t['pal']+2*t['ncol']]))
    idx=gctex.nearest(rgba,pal)
    if t['ncol']<=16:
        tl=gctex.tile(idx,8,8); raw=((tl[0::2]<<4)|tl[1::2]).astype(np.uint8).tobytes()
    else: raw=gctex.tile(idx,8,4).tobytes()
    d[t['off']:t['off']+len(raw)]=raw; return bytes(d)
