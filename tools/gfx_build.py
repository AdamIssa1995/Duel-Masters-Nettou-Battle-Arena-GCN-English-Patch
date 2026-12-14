"""Apply English graphics jobs to add00dat.bin (in place, same entry sizes).
usage: python3 -I tools/gfx_build.py <spec.py> <add00dat.bin in> <out add00dat.bin> [preview dir]"""
import sys,os,struct,runpy,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import gctex,pat,gfxtext
from PIL import Image
class Arc:
    def __init__(s,path):
        s.data=bytearray(open(path,'rb').read())
        n=struct.unpack('>I',s.data[:4])[0]//4
        s.off=struct.unpack('>%dI'%n,s.data[:4*n])
    def get(s,i): return bytes(s.data[s.off[i]:s.off[i+1]])
    def put(s,i,b):
        assert len(b)==s.off[i+1]-s.off[i],(i,len(b)); s.data[s.off[i]:s.off[i+1]]=b
PALMAP={3598:3600,3599:3601}
def tex(arc,i):
    d=arc.get(i); n=arc.get(PALMAP.get(i,i+1))
    r=gctex.decode(d,n); assert r,i; return r[0].copy()
def save_tex(arc,i,img):
    d=arc.get(i); n=arc.get(PALMAP.get(i,i+1)); arc.put(i,gctex.encode(d,img,n))
def label(orig,text,o):
    if 'keepx' in o: o=dict(o,tx=o['keepx'])
    src=orig.copy()
    if 'tx' in o: src[:,:o['tx']]=0
    if 'ty' in o: src[:o['ty']]=0
    st=gfxtext.style(src)
    if st is None: return orig
    if 'box' in o: st['box']=o['box']
    if o.get('hscale'):
        x,y,w,h=st['box']; nh=max(6,int(h*o['hscale'])); st['box']=(x,y+(h-nh)//2,w,nh)
    for k in ('sw','outline'):
        if k in o: st[k]=np.array(o[k]) if k=='outline' else o[k]
    if 'fill' in o: st['fill_rows']=np.array([o['fill']])
    kw={k:o[k] for k in ('font','align','layers','grad','vertical','maxw','valign') if k in o}
    out,sq=gfxtext.render(text,orig.shape[1],orig.shape[0],st,**kw)
    if sq: print('  squeezed:',repr(text),orig.shape)
    bgf={'inpaint':bg_inpaint,'inpaint_dark':bg_inpaint_dark,'rows':bg_rows}.get(o.get('bg'),o.get('bg'))
    base=np.zeros_like(orig) if bgf is None else bgf(orig,dict(st,box=o.get('ibox',st['box'])))
    if 'tx' in o: base[:,:o['tx']]=orig[:,:o['tx']]
    if 'ty' in o: base[:o['ty']]=orig[:o['ty']]
    a=out[...,3:4].astype(np.uint16)
    res=((out*a+base*(255-a))//255).astype(np.uint8); res[...,3]=np.maximum(base[...,3],out[...,3])
    return res
def bg_inpaint(orig,st):
    import cv2
    x,y,w,h=st['box']; L=orig[...,:3].astype(float)@[0.3,0.59,0.11]
    m=np.zeros(orig.shape[:2],np.uint8); sub=(L>190)|(L<70)
    m[y:y+h,x:x+w]=sub[y:y+h,x:x+w]
    m=cv2.dilate(m,np.ones((3,3),np.uint8),iterations=2)
    rgb=cv2.inpaint(np.ascontiguousarray(orig[...,:3]),m,5,cv2.INPAINT_TELEA)
    out=orig.copy(); out[...,:3]=rgb; return out
def bg_inpaint_dark(orig,st):
    import cv2
    x,y,w,h=st['box']; L=orig[...,:3].astype(float)@[0.3,0.59,0.11]
    m=np.zeros(orig.shape[:2],np.uint8); m[y:y+h,x:x+w]=(L<150)[y:y+h,x:x+w]
    m=cv2.dilate(m,np.ones((3,3),np.uint8),iterations=1)
    rgb=cv2.inpaint(np.ascontiguousarray(orig[...,:3]),m,4,cv2.INPAINT_TELEA)
    out=orig.copy(); out[...,:3]=rgb; return out
def bg_rows(orig,st):
    """rebuild a background behind the text by interpolating each row between the text box edges"""
    x,y,w,h=st['box']; b=orig.copy(); x0=max(x-2,0); x1=min(x+w+2,orig.shape[1]-1)
    for yy in range(y,y+h):
        l=orig[yy,x0].astype(float); r=orig[yy,x1].astype(float)
        for xx in range(x0,x1+1):
            t=(xx-x0)/max(x1-x0,1); b[yy,xx]=(l*(1-t)+r*t).astype(np.uint8)
    return b
def text_sel(sp,atlas,o):
    if 'sprites' in o: return list(o['sprites'])
    ah,aw=atlas.shape[:2]; ex=set(o.get('exclude',())); exy=set(map(tuple,o.get('exclude_xy',())))
    def opaque(s):
        cx,cy=pat.cellxy(s['cell'],aw); a=atlas[cy:cy+s['h'],cx:cx+s['w'],3]
        return a.size==0 or (a<255).mean()<o.get('opq',0.05)
    flipped={s['cell'] for s in sp if s['f1']&3}
    return [n for n,s in enumerate(sp) if n not in ex and not opaque(s) and not s['f1']&3 and s['cell'] not in flipped and pat.cellxy(s['cell'],aw) not in exy
            and pat.cellxy(s['cell'],aw)[1]+s['h']<=ah and pat.cellxy(s['cell'],aw)[0]+s['w']<=aw]
def cells_of(s,aw):
    cx,cy=pat.cellxy(s['cell'],aw)
    return {(cy//8+r,cx//8+c) for r in range((s['h']+7)//8) for c in range((s['w']+7)//8)}
def do_atlas(arc,ai,pi,jobs,prev,shared_icon=True,reloc_all=False):
    atlas=tex(arc,ai); orig=atlas.copy(); ah,aw=atlas.shape[:2]; R,C=ah//8,aw//8
    buf=bytearray(arc.get(pi)); P=pat.parse(bytes(buf))
    items=[]; used={}
    for (k,text,o) in jobs:
        sp=P[k]; sel=text_sel(sp,atlas,o)
        if 'tx' in o and sel:
            x0=min(sp[n]['x'] for n in sel); tx=o['tx']
            strad=[n for n in sel if sp[n]['x']-x0<tx<sp[n]['x']+sp[n]['w']-x0]
            for n in strad:
                s=sp[n]; cx,cy=pat.cellxy(s['cell'],aw); col=int(tx-(s['x']-x0))
                if s['f1']&1: atlas[cy:cy+s['h'],cx:cx+s['w']-col]=0
                else: atlas[cy:cy+s['h'],cx+col:cx+s['w']]=0
            sel=[n for n in sel if sp[n]['x']-x0>=tx]
            o=dict(o); del o['tx']
            if sel:
                lp=int(min(sp[n]['x'] for n in sel)-x0-tx)
                if lp>0: o['lpad']=lp
        items.append(dict(k=k,text=text,o=o,sel=sel))
    if shared_icon:
        own={}
        for it in items:
            for n in it['sel']:
                for c in cells_of(P[it['k']][n],aw): own.setdefault(c,set()).add(it['text'])
        for it in items:
            sp=P[it['k']]
            it['sel']=[n for n in it['sel'] if all(len(own[c])==1 for c in cells_of(sp[n],aw))]
    keep=[]
    for it in items:
        sp=P[it['k']]; seen={}; main=[]; dups=[]
        for n in it['sel']:
            if sp[n]['cell'] in seen: dups.append((n,seen[sp[n]['cell']]))
            else: seen[sp[n]['cell']]=n; main.append(n)
        it['sel']=main; it['dups']=dups
        img,(ox,oy)=pat.compose(sp,orig,main)
        if img is None or (img[...,3]>128).sum()==0: print('  SKIP no text sprites:',ai,it['k'],repr(it['text'])); continue
        it.update(img=img,ox=ox,oy=oy)
        cells=set()
        for n in main+[d for d,_ in dups]: cells|=cells_of(sp[n],aw)
        it['cells']=cells; used.setdefault(it['k'],set()).update(main+[d for d,_ in dups]); keep.append(it)
    items=keep
    prot=set()
    for k,sp in enumerate(P):
        for n,s in enumerate(sp):
            if n in used.get(k,()): continue
            if pat.cellxy(s['cell'],aw)[1]+s['h']>ah: continue
            prot|=cells_of(s,aw)
    owner={}
    for it in items:
        for c in it['cells']: owner.setdefault(c,set()).add(it['text'])
    for it in items:
        it['inplace']=not reloc_all and not it['o'].get('relocate') and not it['o'].get('grow') and all(len(owner[c])==1 and c not in prot for c in it['cells']) or bool(it['o'].get('force_inplace'))
    inpl=set().union(*[it['cells'] for it in items if it['inplace']]) if items else set()
    alpha=orig[...,3].reshape(R,8,C,8).max(axis=(1,3))
    free=np.zeros((R,C),bool)
    for it in items:
        if it['inplace']: continue
        for (r,c) in it['cells']:
            if r<R and c<C and (r,c) not in prot and (r,c) not in inpl: free[r,c]=True
    for r in range(R):
        for c in range(C):
            if alpha[r,c]==0 and (r,c) not in prot and (r,c) not in inpl: free[r,c]=True
    for r,c in np.argwhere(free): atlas[r*8:r*8+8,c*8:c*8+8]=0
    fr=np.argwhere(free); dummy=None
    if len(fr): rr,cc=fr[-1]; free[rr,cc]=False; dummy=int(rr*C+cc)
    def alloc(hc,wc):
        for r in range(R-hc+1):
            for c in range(C-wc+1):
                if free[r:r+hc,c:c+wc].all():
                    free[r:r+hc,c:c+wc]=False; return r,c
        return None
    cache={}
    items.sort(key=lambda it:(not it['inplace'],-it['img'].shape[0]*it['img'].shape[1]))
    for it in items:
        k,sel,o=it['k'],it['sel'],it['o']; sp=P[k]; img=it['img']; ox,oy=it['ox'],it['oy']
        orig_pos={n:(sp[n]['x'],sp[n]['y']) for n in sel}
        grow=o.get('grow',0)
        if grow: img=np.pad(img,((0,0),(grow,grow),(0,0))); ox-=grow
        lp=o.get('lpad',0) if not it['inplace'] else 0
        if lp: img=np.pad(img,((0,0),(lp,0),(0,0))); ox-=lp
        ok=False; ox0,oy0=ox,oy
        o0=o
        for hs,notx in ((None,0),(0.85,0),(0.72,0),(0.85,1),(0.72,1),(0.6,1)):
            ox,oy=ox0,oy0; o=dict(o0)
            if hs: o['hscale']=hs
            if notx:
                if 'tx' not in o: continue
                del o['tx']
            new=label(img,it['text'],o)
            if prev: Image.fromarray(np.hstack([img,new])).save(f'{prev}/c{ai:04d}_{k:02d}.png')
            if it['inplace']:
                for n in sel:
                    s=sp[n]; cx,cy=pat.cellxy(s['cell'],aw); X=int(s['x'])-ox; Y=int(s['y'])-oy
                    piece=new[Y:Y+s['h'],X:X+s['w']]
                    if s['f1']&1: piece=piece[:,::-1]
                    if s['f1']&2: piece=piece[::-1]
                    atlas[cy:cy+piece.shape[0],cx:cx+piece.shape[1]]=piece
                ok='inplace'; break
            ys,xs=np.nonzero(new[...,3]>0)
            if len(ys): new=new[ys.min():ys.max()+1,xs.min():xs.max()+1]; ox+=int(xs.min()); oy+=int(ys.min())
            h,w=new.shape[:2]; key=o.get('share') or new.tobytes()+bytes([h,w%256])
            posn=[n for n in sel if sp[n]['f0']&0x20]
            if key in cache: chunks,places,h=cache[key]; ok=True; break
            chunks=places=None
            m=max(1,(w+247)//248)
            vert=h>w*2
            L=h if vert else w
            while m<=len(posn):
                st_=((L+m-1)//m+7)//8*8
                if vert: ch=[(0,y,w,min(st_,h-y)) for y in range(0,h,st_)]
                else: ch=[(x,0,min(st_,w-x),h) for x in range(0,w,st_)]
                snap=free.copy(); pl=[]
                for (x,y,cw,chh) in ch:
                    a_=alloc((chh+7)//8,(cw+7)//8)
                    if a_ is None: pl=None; break
                    pl.append(a_)
                if pl is not None: chunks,places=ch,pl; break
                free[...]=snap; m+=1
            if places is None: continue
            for (x,y,cw,chh),(r,c) in zip(chunks,places): atlas[r*8:r*8+chh,c*8:c*8+cw]=new[y:y+chh,x:x+cw]
            cache[key]=(chunks,places,h); ok=True
            if hs: print('  shrunk',ai,k,repr(it['text']),hs,'icon dropped' if notx else '')
            break
        if ok=='inplace': continue
        if not ok: print('  FAIL atlas full',ai,k,repr(it['text'])); continue
        targets=posn[:len(chunks)]
        for (x,y,cw,chh),(r,c),n in zip(chunks,places,targets):
            s=sp[n]; s.update(w=cw,h=chh,cell=int(r*C+c),f1=s['f1']&~3,x=float(ox+x),y=float(oy+y)); pat.write_sprite(buf,s)
        placed={}
        for ch_,(r,c),n in zip(chunks,places,targets): placed[n]=(ch_,r,c)
        # duplicate layers (e.g. shadows): same offset relative to the main sprite that shares the cell
        layers={}
        for d,m in it['dups']: layers.setdefault(sp[d]['f1'],[]).append((d,m))
        for f1,lst in layers.items():
            d0,m0=lst[0]; dx=sp[d0]['x']-orig_pos[m0][0]; dy=sp[d0]['y']-orig_pos[m0][1]
            ds=[d for d,_ in lst if sp[d]['f0']&0x20]
            for i_,n in enumerate(targets):
                if i_>=len(ds): break
                (x,y,cw,chh),r,c=placed[n]; s=sp[ds[i_]]; s.update(w=cw,h=chh,cell=int(r*C+c),x=float(ox+x+dx),y=float(oy+y+dy)); pat.write_sprite(buf,s)
            for d in [d for d,_ in lst if d not in ds[:len(targets)]]:
                s=sp[d]; s.update(w=8,h=8,cell=dummy); pat.write_sprite(buf,s)
        for n in sel:
            if n in targets: continue
            s=sp[n]; s.update(w=8,h=8,cell=dummy,f1=s['f1']&~3); pat.write_sprite(buf,s)
    if prev:
        m=np.zeros((R,C,3),np.uint8)
        for (r,c) in prot:
            if r<R and c<C: m[r,c]=(160,0,0)
        for (r,c) in inpl:
            if r<R and c<C: m[r,c]=(0,0,200)
        m[free]=(0,200,0)
        Image.fromarray(m).resize((C*8,R*8),Image.NEAREST).save(f'{prev}/map{ai:04d}.png')
    print('  atlas',ai,'free cells left',int(free.sum()),'of',R*C)
    save_tex(arc,ai,atlas); arc.put(pi,bytes(buf))
    if prev:
        Image.fromarray(np.hstack([orig,atlas])).save(f'{prev}/atlas{ai:04d}.png')
        Pn=pat.parse(bytes(buf)); ims=[pat.compose(Pn[k],atlas)[0] for k,_,_ in jobs]
        ims=[i for i in ims if i is not None]
        Wd=max(i.shape[1] for i in ims); S=Image.new('RGBA',(Wd+8,sum(i.shape[0]+4 for i in ims)),(110,40,110,255)); y=0
        for i in ims: I=Image.fromarray(i); S.alpha_composite(I,(4,y)); y+=i.shape[0]+4
        S.save(f'{prev}/res{ai:04d}.png')
def run(spec,arc,prev=None):
    S=runpy.run_path(spec); jobs=S['JOBS']; groups={}
    for j in jobs:
        if j[0]=='whole':
            _,i,text,o=(j+({},))[:4]
            img=tex(arc,i); new=label(img,text,o); save_tex(arc,i,new)
            if prev: Image.fromarray(np.hstack([img,new])).save(f'{prev}/w{i:04d}.png')
        elif j[0]=='pat':
            _,ai,pi,k,text,o=(j+({},))[:6]; groups.setdefault((ai,pi),[]).append((k,text,o))
        elif j[0]=='gim':
            import gim as _gim
            _,i,ti,fn=j; d=arc.get(i); t=_gim.textures(d)[ti]; img=_gim.decode_tex(d,t); new=fn(img)
            arc.put(i,_gim.encode_tex(d,t,new))
            if prev: Image.fromarray(np.hstack([img,new])).save(f'{prev}/g{i:04d}_{ti}.png')
        elif j[0]=='fn':
            j[1](arc)
        elif j[0]=='raw':
            _,i,fn=j; img=tex(arc,i); save_tex(arc,i,fn(img))
    opts=S.get('ATLAS_OPTS',{})
    for (ai,pi),js in groups.items(): do_atlas(arc,ai,pi,js,prev,**opts.get(ai,{}))
    return arc
if __name__=='__main__':
    spec,src,dst=sys.argv[1:4]; prev=sys.argv[4] if len(sys.argv)>4 else None
    if prev: os.makedirs(prev,exist_ok=True)
    arc=run(spec,Arc(src),prev); open(dst,'wb').write(arc.data); print('wrote',dst)
