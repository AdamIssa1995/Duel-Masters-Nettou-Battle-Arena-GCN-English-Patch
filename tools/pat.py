"""PAT sprite-pattern files (follow an atlas in add00dat). Each pattern = list of sprites.
sprite word: byte0 0x20 = has position (else x=y=0), byte1 flags (bit0 = x flip?), byte2 h, byte3 w;
then x,y floats (if positioned), then cell = 8x8 cell index in the atlas (atlas_w/8 cells per row)."""
import struct,sys,numpy as np
def parse(d):
    assert d[:3]==b'PAT'
    n=struct.unpack('>H',d[4:6])[0]; offs=list(struct.unpack('>%dI'%n,d[8:8+4*n]))+[len(d)]
    pats=[]
    for k in range(n):
        o=offs[k]; cnt=struct.unpack('>I',d[o:o+4])[0]; o+=4; sp=[]
        for _ in range(cnt):
            so=o; f0,f1,h,w=d[o:o+4]; o+=4
            if f0&0x20: x,y=struct.unpack('>ff',d[o:o+8]); o+=8
            else: x=y=0.0
            cell=struct.unpack('>I',d[o:o+4])[0]; o+=4
            sp.append(dict(f0=f0,f1=f1,w=w,h=h,x=x,y=y,cell=cell,off=so))
        pats.append(sp)
    return pats
def cellxy(cell,aw): return (cell%(aw//8))*8,(cell//(aw//8))*8
def compose(pat,atlas,only=None):
    """draw a pattern; returns (img, origin)"""
    aw=atlas.shape[1]
    sp=[s for k,s in enumerate(pat) if only is None or k in only]
    if not sp: return None,(0,0)
    x0=min(int(s['x']) for s in sp); y0=min(int(s['y']) for s in sp)
    x1=max(int(s['x'])+s['w'] for s in sp); y1=max(int(s['y'])+s['h'] for s in sp)
    img=np.zeros((y1-y0,x1-x0,4),np.uint8)
    for s in sp:
        cx,cy=cellxy(s['cell'],aw); piece=atlas[cy:cy+s['h'],cx:cx+s['w']]
        if s['f1']&1: piece=piece[:,::-1]
        if s['f1']&2: piece=piece[::-1]
        X=int(s['x'])-x0; Y=int(s['y'])-y0; ph,pw=piece.shape[:2]
        dst=img[Y:Y+ph,X:X+pw]; a=piece[...,3:4].astype(np.uint16)
        dst[...]=(piece*a+dst*(255-a))//255 ; dst[...,3]=np.maximum(dst[...,3],piece[...,3])
    return img,(x0,y0)

def write_sprite(buf,s):
    """write sprite s back into PAT bytes buf at s['off'] (layout must not change)"""
    o=s['off']; buf[o:o+4]=bytes([s['f0'],s['f1'],s['h'],s['w']]); o+=4
    if s['f0']&0x20: buf[o:o+8]=struct.pack('>ff',s['x'],s['y']); o+=8
    buf[o:o+4]=struct.pack('>I',s['cell'])
