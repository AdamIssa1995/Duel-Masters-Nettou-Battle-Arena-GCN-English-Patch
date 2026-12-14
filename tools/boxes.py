"""find text-ish components in a decoded texture and save an annotated, enlarged preview"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import paths
import sys,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage
sys.path.insert(0,__file__.rsplit('/',1)[0]); import gctex
def load(i):
    d=open(paths.WORK+f'/split/add00dat/{i:04d}.bin','rb').read()
    try: n=open(paths.WORK+f'/split/add00dat/{i+1:04d}.bin','rb').read()
    except: n=None
    return gctex.decode(d,n)[0]
def boxes(img,gx=3,gy=1):
    m=img[...,3]>40
    m=ndimage.binary_dilation(m,np.ones((2*gy+1,2*gx+1)))
    lab,n=ndimage.label(m)
    return [(s[1].start,s[0].start,s[1].stop-s[1].start,s[0].stop-s[0].start) for s in ndimage.find_objects(lab)]
if __name__=='__main__':
    i=int(sys.argv[1]); sc=int(sys.argv[2]) if len(sys.argv)>2 else 2
    img=load(i); bx=boxes(img)
    bg=np.zeros_like(img); bg[...]=(90,90,110,255)
    a=img[...,3:4]/255; comp=(img[...,:3]*a+bg[...,:3]*(1-a)).astype(np.uint8)
    P=Image.fromarray(comp).resize((img.shape[1]*sc,img.shape[0]*sc),Image.NEAREST); d=ImageDraw.Draw(P)
    for k,(x,y,w,h) in enumerate(bx):
        d.rectangle([x*sc,y*sc,(x+w)*sc-1,(y+h)*sc-1],outline=(255,0,0)); d.text((x*sc+1,y*sc),str(k),fill=(255,255,0))
        print(k,x,y,w,h)
    P.save(f'/tmp/box_{i}.png')
