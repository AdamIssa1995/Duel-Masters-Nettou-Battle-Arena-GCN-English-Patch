"""Redraw the rules-text box and type tag on 200x288 card faces (add00 935+k)."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
FD='/usr/share/fonts/opentype/inter/'
SS=4
X0,X1,Y0,Y1=24,178,192,253          # text area (inside spell frame)
def _font(name,px): return ImageFont.truetype(FD+name,int(px*SS))
def _wrap(text,f,w):
    lines=[]
    for para in text.split('\n'):
        cur=''
        for word in para.split(' '):
            t=(cur+' '+word).strip()
            if f.getlength(t)<=w or not cur: cur=t
            else: lines.append(cur); cur=word
        lines.append(cur)
    return lines
def _clean(img,box):
    x0,y0,x1,y1=box
    reg=img[y0:y1,x0:x1,:3].astype(np.int16)
    lum=reg.mean(2)
    med=cv2.medianBlur(np.ascontiguousarray(img[y0:y1,x0:x1,:3]),15).astype(np.int16)
    m=(lum<150)|(np.abs(reg-med).sum(2)>110)
    m=cv2.dilate(m.astype(np.uint8)*255,np.ones((3,3),np.uint8))
    out=img.copy()
    rgb=np.ascontiguousarray(img[...,:3]); full=np.zeros(img.shape[:2],np.uint8); full[y0:y1,x0:x1]=m
    out[...,:3]=cv2.inpaint(rgb,full,3,cv2.INPAINT_TELEA)
    return out
def _layout(effect,flavor):
    W=(X1-X0-2)*SS; H=(Y1-Y0)*SS
    for ep in (7,6.5,6,5.5,5,4.6,4.2):
        fe=_font('Inter-SemiBold.otf',ep); ff=_font('Inter-MediumItalic.otf',max(4.2,ep-1.2))
        le=_wrap(effect,fe,W) if effect else []
        lf=_wrap(flavor,ff,W) if flavor else []
        he=len(le)*ep*1.18*SS; hf=len(lf)*(max(4.2,ep-1.2))*1.18*SS
        gap=(2*SS if le and lf else 0)
        if he+hf+gap<=H: return fe,ff,le,lf,ep
    # still too long: drop flavour
    for ep in (6,5,4.6,4.2,3.9):
        fe=_font('Inter-SemiBold.otf',ep); le=_wrap(effect,fe,W)
        if len(le)*ep*1.18*SS<=H: return fe,None,le,[],ep
    return fe,None,le,[],ep
def redraw(img,effect,flavor,spell):
    effect=effect.replace('↓',' ').strip()
    if effect.rstrip('.').lower() in ('no abilities','no ability',''): effect=''
    flavor=(flavor or '').replace('↓',' ').strip()
    out=_clean(img,(X0-2,Y0-1,X1+2,Y1))
    # type tag
    ty0,ty1=183,191; tx0,tx1=(22,70)
    out=out.copy()
    ref=out[185:189,22:24,:3].astype(int).mean(1)          # per-row pill colour
    endx=90
    for x in range(70,100):
        if np.abs(out[186,x,:3].astype(int)-ref[1]).sum()>60: endx=x; break
    for r in range(4): out[185+r,24:endx-1,:3]=ref[r].astype(np.uint8)
    plum=float(ref.mean())
    tg=Image.new('RGBA',((tx1-tx0)*SS,(ty1-ty0)*SS),(0,0,0,0)); f=_font('Inter-Bold.otf',5.6)
    d=ImageDraw.Draw(tg); d.text((5*SS,(ty1-ty0)*SS/2),'Spell' if spell else 'Creature',font=f,fill=(30,30,30,255) if plum>130 else (250,250,250,255),anchor='lm')
    tg=tg.resize((tx1-tx0,ty1-ty0),Image.LANCZOS); b=Image.fromarray(out); b.alpha_composite(tg,(tx0,ty0)); out=np.array(b)
    fe,ff,le,lf,ep=_layout(effect,flavor)
    W=(X1-X0)*SS; H=(Y1-Y0)*SS
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    y=0
    for l in le: d.text((SS,y),l,font=fe,fill=(25,25,25,255),stroke_width=SS,stroke_fill=(255,255,255,150)); y+=ep*1.18*SS
    if lf:
        fp=max(4.2,ep-1.2); y=H-len(lf)*fp*1.18*SS
        for l in lf: d.text((SS,y),l,font=ff,fill=(40,40,40,255),stroke_width=SS,stroke_fill=(255,255,255,150)); y+=fp*1.18*SS
    lay=lay.resize((X1-X0,Y1-Y0),Image.LANCZOS)
    base=Image.fromarray(out); base.alpha_composite(lay,(X0,Y0))
    return np.array(base)
