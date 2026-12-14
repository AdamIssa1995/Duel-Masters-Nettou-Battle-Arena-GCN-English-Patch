"""enlarged preview of a texture (or a crop) with a coordinate grid, for picking label rectangles"""
import sys,numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,__file__.rsplit('/',1)[0]); import boxes
i=int(sys.argv[1]); sc=int(sys.argv[2]); x0,y0,x1,y1=(map(int,sys.argv[3].split(','))) if len(sys.argv)>3 else (0,0,None,None)
img=boxes.load(i)[y0:y1,x0:x1]
a=img[...,3:4]/255; bgc=np.array([200,0,200]) if '--mag' in sys.argv else np.array([40,40,48])
comp=(img[...,:3]*a+bgc*(1-a)).astype(np.uint8)
h,w=comp.shape[:2]; P=Image.fromarray(comp).resize((w*sc,h*sc),Image.NEAREST); d=ImageDraw.Draw(P)
for x in range(0,w,8):
    d.line([(x*sc,0),(x*sc,h*sc)],fill=(255,255,0) if (x+x0)%32==0 else (90,90,0))
    if (x+x0)%32==0: d.text((x*sc+2,0),str(x+x0),fill=(255,255,0))
for y in range(0,h,8):
    d.line([(0,y*sc),(w*sc,y*sc)],fill=(0,255,255) if (y+y0)%32==0 else (0,90,90))
    if (y+y0)%32==0: d.text((0,y*sc+2),str(y+y0),fill=(0,255,255))
P.save(f'/tmp/grid_{i}.png')
