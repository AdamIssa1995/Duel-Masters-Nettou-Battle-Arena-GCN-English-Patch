"""draw English labels in the style of the original Japanese label"""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
FONTS={'bold':'/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf','black':'/usr/share/fonts/opentype/inter/Inter-Black.otf',
       'semi':'/usr/share/fonts/opentype/inter/Inter-SemiBold.otf','reg':'/usr/share/fonts/opentype/inter/Inter-Medium.otf'}
def lum(c): return c[...,0]*0.3+c[...,1]*0.59+c[...,2]*0.11
def style(img):
    """estimate fill colour per row, outline colour and text box from an original label"""
    a=img[...,3]>128; ys,xs=np.nonzero(a)
    if len(ys)==0: return None
    y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    L=lum(img[...,:3].astype(float))
    op=img[a][:,:3].astype(float); l=lum(op)
    thr=(np.percentile(l,10)+np.percentile(l,90))/2
    dark=op[l<thr]; outline=np.median(dark,0) if len(dark) else np.array([0,0,0])
    rows=[]
    for y in range(y0,y1):
        m=a[y]&(L[y]>=thr)
        rows.append(np.median(img[y][m][:,:3],0) if m.sum()>0 else None)
    good=[r for r in rows if r is not None]; dflt=np.median(good,0) if good else np.array([255,255,255])
    rows=np.array([r if r is not None else dflt for r in rows])
    # stroke width ~ run length of dark pixels at the left edge of strokes
    runs=[]
    for y in range(y0,y1):
        row=a[y]&(L[y]<thr); 
        r=0
        for v in row:
            if v: r+=1
            elif r: runs.append(r); r=0
    sw=int(np.clip(np.median(runs) if runs else 1,1,3))
    return dict(box=(x0,y0,x1-x0,y1-y0),fill_rows=rows,outline=outline,sw=sw)
FONTS.update({'bi':'/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf','ebi':'/usr/share/fonts/opentype/inter/Inter-ExtraBoldItalic.otf',
  'disp':'/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf','dispb':'/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'})
def _masks(text,font,size,widths,ss,vertical):
    f=ImageFont.truetype(FONTS[font],size*ss)
    tot=int(sum(widths)*ss)
    if vertical: text='\n'.join(text)
    dummy=ImageDraw.Draw(Image.new('L',(1,1)))
    kw=dict(font=f,align='center',spacing=-int(size*ss*0.1) if vertical else 4)
    b=dummy.multiline_textbbox((0,0),text,stroke_width=tot,**kw)
    if not vertical:
        r=dummy.textbbox((0,0),'Hgy',font=f,stroke_width=tot); b=(b[0],min(b[1],r[1]),b[2],max(b[3],r[3]))
    b=[int(round(v)) for v in b]; w=b[2]-b[0]+2*ss; h=b[3]-b[1]+2*ss; org=(ss-b[0],ss-b[1])
    ms=[]
    acc=tot
    for wd in widths:          # outermost first
        m=Image.new('L',(w,h),0); ImageDraw.Draw(m).multiline_text(org,text,fill=255,stroke_width=acc,stroke_fill=255,**kw); ms.append(m); acc-=int(wd*ss)
    m=Image.new('L',(w,h),0); ImageDraw.Draw(m).multiline_text(org,text,fill=255,**kw); ms.append(m)
    return ms
def render(text,W,H,st,font='bold',align='c',ss=4,layers=None,grad=None,vertical=False,maxw=None,valign='c'):
    """render text into a WxH RGBA image, placed over the original text box st['box']"""
    bx,by,bw,bh=st['box']
    if layers is None: layers=[(tuple(st['outline']),st['sw'])]
    widths=[w for _,w in layers]
    size=bh
    ms=_masks(text,font,size,widths,ss,vertical)
    nh=ms[0].height/ss
    target=bh if not vertical else bh
    size=max(5,int(round(size*target/nh))); ms=_masks(text,font,size,widths,ss,vertical)
    oh=max(1,round(ms[0].height/ss)); ow=max(1,round(ms[0].width/ss)); nat=ow
    lim=min(W-2,maxw) if maxw else W-2
    if vertical: lim=min(lim,bw+2)
    if ow>lim: ow=max(1,int(lim))
    A=[np.asarray(m.resize((ow,oh),Image.LANCZOS)).astype(float)/255 for m in ms]
    # colours
    if grad is not None:
        t=np.linspace(0,1,oh)[:,None]; fillc=np.array(grad[0],float)*(1-t)+np.array(grad[1],float)*t
    else:
        rows=st['fill_rows']; n=len(rows); idx=np.clip(((np.arange(oh)-1)/max(oh-2,1)*n).astype(int),0,n-1); fillc=rows[idx].astype(float)
    img=np.zeros((oh,ow,3)); alpha=np.zeros((oh,ow))
    cols=[np.array(c,float)[None,None,:]*np.ones((oh,ow,1)) for c,_ in layers]+[fillc[:,None,:]*np.ones((1,ow,1))]
    for c,a in zip(cols,A):
        a=a[...,None]; img=img*(1-a)+c*a; alpha=np.maximum(alpha,a[...,0])
    out=np.zeros((H,W,4),np.uint8)
    if align=='c': ox=int(round(bx+bw/2-ow/2))
    elif align=='l': ox=bx
    else: ox=bx+bw-ow
    oy=int(round(by+bh/2-oh/2)) if valign=='c' else by
    ox=min(max(ox,0),max(W-ow,0)); oy=min(max(oy,0),max(H-oh,0))
    hh=min(oh,H-oy); ww=min(ow,W-ox)
    out[oy:oy+hh,ox:ox+ww,:3]=np.clip(img[:hh,:ww],0,255); out[oy:oy+hh,ox:ox+ww,3]=np.clip(alpha[:hh,:ww]*255*1.1,0,255)
    return out,ow<nat and ow<nat*0.999
