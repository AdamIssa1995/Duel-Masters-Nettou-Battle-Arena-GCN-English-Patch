"""Decode/encode the game's 'BMP' textures (GameCube tiled formats).
type 1: CI4 + inline palette (count entries)      type 4: RGBA8 (4x4 tiles, AR/GB planes)
type 5: CI4 + inline 16-colour palette at 0x20    type 6: CI4, palette in the next file (type 7)
type 8: CI8 + inline palette (padded to 32)       type 9: CI8, palette in the next file (type 10)
Palettes are RGB5A3. Header: 'BMP', type, u32 palette count, u32 w, u32 h, pad to 0x20."""
import struct
import numpy as np
def hdr(d): return d[3],struct.unpack('>I',d[4:8])[0],*struct.unpack('>II',d[8:16])
def pal_rgba(raw):
    v=np.frombuffer(raw,'>u2').astype(np.uint32)
    op=(v&0x8000)!=0
    r=np.where(op,((v>>10)&31)*255//31,((v>>8)&15)*17); g=np.where(op,((v>>5)&31)*255//31,((v>>4)&15)*17)
    b=np.where(op,(v&31)*255//31,(v&15)*17); a=np.where(op,255,((v>>12)&7)*255//7)
    return np.stack([r,g,b,a],1).astype(np.uint8)
def untile(idx,w,h,bw,bh):
    W=(w+bw-1)//bw*bw; H=(h+bh-1)//bh*bh
    t=idx[:W*H].reshape(H//bh,W//bw,bh,bw).transpose(0,2,1,3).reshape(H,W)
    return t[:h,:w]
def tile(img,bw,bh):
    h,w=img.shape[:2]; W=(w+bw-1)//bw*bw; H=(h+bh-1)//bh*bh
    p=np.zeros((H,W),img.dtype); p[:h,:w]=img
    return p.reshape(H//bh,bh,W//bw,bw).transpose(0,2,1,3).reshape(-1)
def ci4_idx(raw,w,h):
    b=np.frombuffer(raw,np.uint8); n=np.empty(b.size*2,np.uint8); n[0::2]=b>>4; n[1::2]=b&15
    return untile(n,w,h,8,8)
def ci8_idx(raw,w,h): return untile(np.frombuffer(raw,np.uint8),w,h,8,4)
def pal_off(cnt): return 0x20+((cnt*2+31)//32)*32
def decode(d,nextd=None):
    """returns (RGBA array, info dict) or None"""
    typ,cnt,w,h=hdr(d)
    if typ in (1,5):
        po=pal_off(cnt); pal=pal_rgba(d[0x20:0x20+cnt*2]); pal=np.vstack([pal,np.zeros((16-len(pal),4),np.uint8)])
        return pal[ci4_idx(d[po:],w,h)],dict(typ=typ,cnt=cnt)
    if typ==8:
        po=pal_off(cnt); pal=pal_rgba(d[0x20:0x20+cnt*2]); pal=np.vstack([pal,np.zeros((256-len(pal),4),np.uint8)])
        return pal[ci8_idx(d[po:],w,h)],dict(typ=typ,cnt=cnt)
    if typ in (6,9) and nextd is not None and nextd[:3]==b'BMP' and nextd[3] in (7,10):
        n=16 if typ==6 else 256; c2=min(hdr(nextd)[1],n); pal=pal_rgba(nextd[0x20:0x20+c2*2])
        pal=np.vstack([pal,np.zeros((n-len(pal),4),np.uint8)])
        idx=ci4_idx(d[0x20:],w,h) if typ==6 else ci8_idx(d[0x20:],w,h)
        return pal[idx],dict(typ=typ,cnt=c2)
    if typ==4:
        W=(w+3)//4*4; H=(h+3)//4*4; raw=np.frombuffer(d[0x20:0x20+W*H*4],np.uint8).reshape(-1,2,16,2)
        ar=raw[:,0]; gb=raw[:,1]
        blk=np.stack([ar[...,1],gb[...,0],gb[...,1],ar[...,0]],-1).reshape(H//4,W//4,4,4,4).transpose(0,2,1,3,4).reshape(H,W,4)
        return blk[:h,:w],dict(typ=4)
    return None

def nearest(rgba,pal):
    """index of the nearest palette entry for each pixel (alpha weighted heavily)"""
    flat=rgba.reshape(-1,4); u,inv=np.unique(flat,axis=0,return_inverse=True)
    return _nearest(u,pal)[inv.reshape(-1)].reshape(rgba.shape[:2]).astype(np.uint8)
def _nearest(x,pal):
    p=pal.astype(np.int32); x=x.astype(np.int32)
    best=np.zeros(len(x),np.int64); bd=np.full(len(x),1<<60,np.int64)
    for i,c in enumerate(p):
        dd=((x[:,:3]-c[:3])**2).sum(1)*(x[:,3]>0)*(c[3]>0)+((x[:,3]-c[3])**2)*4
        m=dd<bd; bd[m]=dd[m]; best[m]=i
    return best
def encode(d,rgba,nextd=None):
    """re-encode an RGBA image into texture file d (same type, size and palette). returns new bytes"""
    typ,cnt,w,h=hdr(d); assert rgba.shape[:2]==(h,w)
    out=bytearray(d)
    if typ in (1,5,8):
        po=pal_off(cnt); pal=pal_rgba(d[0x20:0x20+cnt*2])
    elif typ in (6,9):
        pal=pal_rgba(nextd[0x20:0x20+min(hdr(nextd)[1],16 if typ==6 else 256)*2]); po=0x20
    elif typ==4:
        W=(w+3)//4*4; H=(h+3)//4*4; p=np.zeros((H,W,4),np.uint8); p[:h,:w]=rgba
        blk=p.reshape(H//4,4,W//4,4,4).transpose(0,2,1,3,4).reshape(-1,16,4)
        ar=np.stack([blk[...,3],blk[...,0]],-1).reshape(-1,32); gb=np.stack([blk[...,1],blk[...,2]],-1).reshape(-1,32)
        raw=np.concatenate([ar,gb],1).tobytes(); out[0x20:0x20+len(raw)]=raw; return bytes(out)
    else: raise ValueError(typ)
    idx=nearest(rgba,pal)
    if typ in (1,5,6):
        t=tile(idx,8,8); raw=((t[0::2]<<4)|t[1::2]).astype(np.uint8).tobytes()
    else:
        raw=tile(idx,8,4).tobytes()
    out[po:po+len(raw)]=raw
    return bytes(out)
