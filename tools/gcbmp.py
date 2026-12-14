"""Decode the game's 'BMP' texture files (GameCube formats)."""
import struct
from PIL import Image
def rgb5a3(v):
    if v&0x8000: r=(v>>10)&31; g=(v>>5)&31; b=v&31; return (r*255//31,g*255//31,b*255//31,255)
    a=(v>>12)&7; r=(v>>8)&15; g=(v>>4)&15; b=v&15; return (r*17,g*17,b*17,a*255//7)
def decode(d, tiled=True):
    typ=d[3]; w,h=struct.unpack('>II',d[8:16])
    return typ,w,h
def ci4(d,w,h,pal,off,tiled=True):
    img=Image.new('RGBA',(w,h)); px=img.load(); i=off
    if tiled:
        for by in range(0,h,8):
            for bx in range(0,w,8):
                for y in range(8):
                    for x in range(0,8,2):
                        b=d[i]; i+=1
                        for k,v in ((0,b>>4),(1,b&15)):
                            X=bx+x+k; Y=by+y
                            if X<w and Y<h: px[X,Y]=pal[v]
    else:
        for y in range(h):
            for x in range(0,w,2):
                b=d[i]; i+=1; px[x,y]=pal[b>>4]; px[x+1,y]=pal[b&15]
    return img
