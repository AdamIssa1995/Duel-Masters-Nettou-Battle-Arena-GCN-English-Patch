import os as _os, sys as _sys; _sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..', 'tools')); import paths
# English graphics jobs for add00dat.bin (see tools/gfx_build.py)
import json,os
J=[]
KEEP={3297:[(464,232)]}
def P(atlas,pat,ks,text,**o):
    if atlas in KEEP: o.setdefault('exclude_xy',KEEP[atlas])
    for k in ([ks] if isinstance(ks,int) else ks): J.append(('pat',atlas,pat,k,text,o))
def W(i,text,**o): J.append(('whole',i,text,o))
NAMES={'shobu':'Shobu Kirifuda','kokujo':'Kokujo','hakuoh':'Hakuoh','mimi':'Mimi Tasogare','mikuni':'Mikuni','makoto':'Makoto Aizen',
 'gyujiro':'Gyujiro Jahan','kintaro':'Kintaro Naniwa','jabira':'Jabira','toru':'Toru Kamiya','knight':'Knight','katsuri':'Katsuri Kirifuda',
 'root':'Dr. Root','kabuto':'Kabutomaru','rekuta':'Rekuta Kadoko','sayuki':'Sayuki Manaka','sho':'Sho Godai'}
# ---- home / map / shop / config -------------------------------------------------
P(3471,3473,0,'Home')
for ks,t in [((2,8),'Go Out'),((3,9),'Config'),((4,10),'Status'),((5,11),'Load'),((6,12),'Save'),((7,13),'Deck Tuning')]: P(3471,3473,ks,t)
P(3498,3500,0,'World Map')
for ks,t in [((1,4,7),'Home'),((2,5,8),'Battle Arena'),((3,6,9),'Shop')]: P(3498,3500,ks,t)
for a,p in ((3407,3409),(3483,3485)):
    P(a,p,0,'Shop')
    for ks,t in [((2,5),'Buy Packs'),((3,6),'Deck Tuning'),((4,7),'Go Out')]: P(a,p,ks,t)
P(3459,3461,0,'Config')
for ks,t in [((1,5),'Hint Messages'),((2,6),'Card Animation'),((3,7),'Sound'),((4,8),'Done'),((11,17),'Stereo'),((12,18),'Mono'),
             ((14,20),'Sound Test'),(21,'Sound Test'),((24,27),'Back')]: P(3459,3461,ks,t)
# ---- name entry / guardian civilization ----------------------------------------
P(3513,3515,0,'Enter Name'); P(3513,3515,2,'Name',align='l',opq=0.05); P(3513,3515,16,'Enter Ace Message'); P(3513,3515,17,'Ace Message',align='l',opq=0.05)
for ks,t in [((3,6),'Hiragana'),((4,7),'Katakana'),((5,8),'ABC 123')]: P(3513,3515,ks,t)
P(3517,3519,0,'Enter Name'); P(3517,3519,3,'Name',align='l')
P(3517,3519,(9,10,11),'Confirm'); P(3517,3519,(12,13,14),'Redo')
# ---- deck select / save / status ------------------------------------------------
for k,t in enumerate(['Defensive','Tricky','Destruction','Beatdown','Fatty']): P(3522,3524,k,f'{k+1}   {t}',xmin=85,align='l',relocate=True)
P(3522,3524,17,'Creature',sprites=[20,21,22,23,24]); P(3522,3524,17,'Spell',sprites=[25,26,27,28])
for sp_,ty,t in [([0],43,'Light'),([1,2,3,4,5,6,7,8],35,'Water'),([9,10,11,12,13],28,'Darkness'),([14],43,'Fire'),([15,16,17,18,19],31,'Nature')]:
    P(3522,3524,17,t,sprites=sp_,ty=ty,opq=0,**({'box':(0,ty,88,15),'relocate':True} if t=='Darkness' else {}))
for k,t in [(12,'Card Name'),(13,'Qty'),(14,'Power'),(15,'Deck List'),(16,'Deck Select')]: P(3522,3524,k,t)
P(3542,3544,0,'Save'); P(3542,3544,1,'Load'); P(3542,3544,4,'Slot A'); P(3542,3544,5,'Slot B'); P(3542,3544,11,'Card Trade')
for ks,t in [((12,15),'1P Cards'),((13,16),'2P Cards'),((14,17),'Start Trade')]: P(3542,3544,ks,t)
P(3568,3570,0,'Status'); P(3568,3570,8,'Matches'); P(3568,3570,9,'Wins'); P(3568,3570,10,'Losses'); P(3568,3570,11,'Win %')
P(3568,3570,27,'GBA Battle')
for k,n in zip(range(28,44),['sayuki','rekuta','jabira','toru','kintaro','mikuni','makoto','kabuto','gyujiro','mimi','kokujo','hakuoh','shobu','knight','katsuri','root']):
    P(3568,3570,k,NAMES[n],align='l')
for k in range(4): P(3568,3570,(48+k,52+k),f'Series {k+1}')
P(3571,3573,0,'Deck Select'); P(3571,3573,9,'Card File'); P(3571,3573,17,'Ace')
for k in range(4): P(3571,3573,(1+k,5+k),f'Deck {k+1}'); P(3587,3589,k,f'Deck {k+1}',tx=26)
P(3611,3613,(0,1),'Card File'); P(3611,3613,(28,33),'Slot A'); P(3611,3613,(29,34),'Slot B'); P(3611,3613,35,'Card Select')
# ---- title / GBA -------------------------------------------------------------------
for ks,t in [((0,5),'New Game'),((1,6),'Continue'),((2,7),'Trade'),((3,8),'GBA Battle'),((4,9),'GBA Link')]: P(3978,3982,ks,t)
P(3959,3961,0,'GBA Link'); P(3959,3961,4,'GameCube'); P(3959,3961,5,'Game Boy Advance')
for k,t in [(3,'Check Connection'),(4,'Connected'),(5,'Ready')]: P(3962,3964,k,t,sprites=[8,9,10])
for ks,t in [(0,'GBA Battle'),(1,'Deck Select 1P'),(2,'Deck Select 2P'),
             ((9,11),'Choose a Preset Deck'),((10,12),'Load from Save Data'),(13,'Deck Select'),((14,17),'Pick 1P Deck'),
             ((15,18),'Pick 2P Deck'),((16,19),'Selection Done')]: P(3962,3964,ks,t,opq=0.2)
# ---- battle arena dome -----------------------------------------------------------
P(3297,3299,0,'Battle Arena')
for ks,t in [((1,4,7),'Tournament'),((2,5,8),'Free Duel'),((3,6,9),'Tutorial')]: P(3297,3299,ks,t)
TOURN=['Mini Tournament','Survival Tournament','Ultra Tournament','Ultimate Tournament']
DECKS=['Basic','Evolution','Destruction','Black Shadow']
for base in (10,14,18,50,54,58):
    for k in range(4): P(3297,3299,base+k,TOURN[k])
for base in (22,26,30,38,42,46):
    for k in range(4): P(3297,3299,base+k,DECKS[k])
# ---- VS screen / rounds ------------------------------------------------------------
for k in range(6): P(3325,3327,2+k,f'Round {k+1}')
P(3325,3327,8,'Semifinal'); P(3325,3327,9,'Final')
for k,n in zip(range(11,28),['shobu','hakuoh','kokujo','mimi','mikuni','makoto','gyujiro','toru','kabuto','kintaro','jabira','root','knight','katsuri','rekuta','sayuki','sho']):
    P(3325,3327,k,NAMES[n],hscale=0.85)
for k,t in enumerate(['Round 2','Round 3','Round 4','Round 5','Round 6','Semifinal','Final']): W(3342+k,t)
for k,t in enumerate(['Mini\nTournament','Survival\nTournament','Ultra\nTournament','Ultimate\nTournament']): W(3579+k,t)
for k in range(4): W(3583+k,f'Series {k+1}')
# ---- civilization select -------------------------------------------------------------
CIV=['Light','Water','Darkness','Fire','Nature']
P(3328,3330,6,'Current Guardian Civ.'); P(3328,3330,7,'Next Guardian Civ.')
PLATE=dict(bg='inpaint',opq=0,layers=[((20,15,10),2)],fill=(246,240,206))
for k in range(5): P(3328,3330,8+k,CIV[k]); P(3328,3330,k,CIV[k],box=(88,13,158,34),**PLATE)
for k in range(4,9): P(3517,3519,k,'Guardian Civ.',box=(46,12,182,32),ibox=(42,8,190,42),**PLATE)
# ---- battle UI ------------------------------------------------------------------------
P(465,467,25,'My Graveyard',tx=26,share='mygy'); P(465,467,31,'Opp. Graveyard',tx=26,share='oppgy')
for k,t in [(23,'My Hand'),(24,'My Deck'),(30,"Opp. Hand"),(32,'Select Card'),
            (33,'Check Cards'),(34,'Set Order')]:
    P(465,467,k,t,tx=26)
P(465,467,43,'Evolution Creature',xmin=30)
P(465,467,41,"Opp. Graveyard",share='oppgy'); P(465,467,42,'My Graveyard',share='mygy')
for k,t in [(47,'Charge Locked'),(29,'Left')]: P(465,467,k,t)
for k,t in [(38,'BACK'),(39,'QUIT'),(40,'OK'),(45,'END'),(46,'LOCK')]: P(465,467,k,t,vertical=True,font='bold')
for k,t in [(2,'BACK'),(3,'UP')]: P(818,820,k,t,vertical=True,font='bold')
def _down818(img):
    """card-details 'DOWN' button: only 24x32 px, too short for four stacked letters, so draw the word rotated"""
    import numpy as np, pat as _pat
    from PIL import Image,ImageDraw,ImageFont
    f=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf',44)
    t=Image.new('RGBA',(160,64),(0,0,0,0)); d=ImageDraw.Draw(t)
    d.text((80,32),'DOWN',font=f,anchor='mm',fill=(255,255,255,255),stroke_width=5,stroke_fill=(40,40,40,255))
    t=t.crop(t.getbbox()).rotate(-90,expand=True)
    t=t.resize((max(1,round(t.width*31/t.height)),31),Image.LANCZOS)
    can=np.zeros((32,24,4),np.uint8); x0=(24-t.width)//2; can[0:31,x0:x0+t.width]=np.asarray(t)
    aw=img.shape[1]; out=img.copy()
    for cell,x,y,w in ((29,0,0,16),(32,0,16,16),(31,16,0,8),(34,16,16,8)):
        cx,cy=_pat.cellxy(cell,aw); out[cy:cy+16,cx:cx+w]=can[y:y+16,x:x+w]
    return out
J.append(('raw',818,_down818))
STEP=['Untap Step','Untap Step','Draw Step','Draw Step','Charge Step','Charge Step','Main Step','Main Step','Choose Mana','Choose Mana',
      'Attack Step','Attack Step','Choose Target','Choose Target','Choose Blocker','Choose Blocker','End Step','End Step']
# ---- standalone labels -----------------------------------------------------------------
PL=['shobu','kokujo','hakuoh','mimi','mikuni','makoto','gyujiro','kintaro','jabira','toru','knight','katsuri','root','kabuto','rekuta','sayuki']
for k,n in enumerate(PL): W(700+7*k,NAMES[n])
for i,n in zip(range(3281,3297),['root','katsuri','knight','shobu','hakuoh','kokujo','mimi','kabuto','makoto','gyujiro','mikuni','kintaro','toru','jabira','rekuta','sayuki']): W(i,NAMES[n])
for i,n in zip(range(3381,3397),['root','katsuri','knight','shobu','hakuoh','kokujo','mimi','kabuto','makoto','gyujiro','mikuni','kintaro','toru','jabira','rekuta','sayuki']): W(i,NAMES[n],font='bi')
for i,t in zip(range(878,885),['Cost','Power','Super Rare','Very Rare','Rare','Uncommon','Common']): W(i,t,align='l')
RACES=['Angel Command','Starlight Tree','Initiate','Berserker','Guardian','Light Bringer','Mecha Thunder','Leviathan','Cyber Virus','Liquid People',
 'Gel Fish','Fish','Cyber Lord','Cyber Cluster','Demon Command','Living Dead','Ghost','Parasite Worm','Dark Lord','Chimera','Brain Jacker','Hedrian',
 'Armored Dragon','Armored Wyvern','Dragonoid','Human','Armorloid','Rock Beast','Machine Eater','Fire Bird','Horned Beast','Giant Insect',
 'Beast Folk','Colony Beetle','Balloon Mushroom','Tree Folk','Giant']
for k,t in enumerate(RACES): W(898+k,t)
# ---- card names --------------------------------------------------------------------------
_cards=json.load(open(paths.SCRIPT_EN))['cards']
for k,c in enumerate(_cards):
    W(3640+k,c['name']['en'],align='l',font='semi'); W(1241+k,c['name']['en'],align='l',font='reg')
import struct as _st
_dol=open(paths.EXTRACTED+'/sys/main.dol','rb').read()
def _race(k):
    o=0x8009d458+k*260-0x8009c600+0x99600; return _st.unpack('>h',_dol[o+28:o+30])[0]
FACE=dict(bg='inpaint_dark',layers=[((255,255,255),1)],fill=(15,15,15),font='bold')
for k,c in enumerate(_cards):
    r=_race(k)
    if r<0: W(935+k,c['name']['en'],box=(46,19,140,13),ibox=(46,18,140,16),**FACE)
    else:
        W(935+k,c['name']['en'],box=(46,17,140,13),ibox=(46,13,140,20),**FACE)
        W(935+k,RACES[r-1],box=(60,34,110,7),ibox=(50,33,130,9),bg='inpaint_dark',layers=[((255,255,255),0)],fill=(0,0,0),font='bold')
JOBS=J
ATLAS_OPTS={a:dict(shared_icon=False) for a in (3325,3542,3962,465,3571,3587,818)}
ATLAS_OPTS[3325]['reloc_all']=True
# ---- battle splashes -------------------------------------------------------------------
W2=((255,255,255),3); B2=((0,0,0),2)
SPL=[(637,639,'You Win!!',[(255,244,40),(235,90,0)],[W2,B2]),
     (641,643,'You Lose!!',[(225,215,255),(100,90,225)],[W2,B2]),
     (654,656,'Turn Change!',[(110,235,255),(0,120,175)],[W2,B2]),
     (668,670,'Direct Attack!!',[(255,255,90),(185,155,0)],[((140,140,140),3),B2]),
     (672,674,'Double Break!!',[(215,120,95),(125,40,25)],[((140,140,140),3),B2]),
     (676,678,'Crew Break!!',[(110,140,255),(20,40,170)],[((140,140,140),3),B2]),
     (680,682,'Shield Trigger!!',[(80,180,175),(15,85,95)],[((140,140,140),3),B2]),
     (684,686,'Slayer!',[(225,210,255),(120,95,200)],[((150,0,0),2),((40,0,0),1)])]
for a,p,t,gr,ly in SPL: P(a,p,0,t,font='bi',grad=gr,layers=ly,opq=0)
for k,t in enumerate(STEP): W(505+k,t,bg='inpaint',ibox=(6,8,164,32),box=(10,12,156,24),layers=[((0,0,0),2)],fill=(255,255,255))
JOBS=J
# ---- card face rules text + type tag ---------------------------------------------------
import sys as _sys; pass
import cardface as _cf
for k,c in enumerate(_cards):
    J.append(('raw',935+k,(lambda img,c=c,k=k: _cf.redraw(img,c['text']['en'],c['flavor']['en'],_race(k)<0))))
JOBS=J
# ---- X-button / help plates (black text on textured purple plate) ------------------------
DARKPLATE=dict(bg='inpaint',opq=0,layers=[],fill=(15,15,15),font='bold',align='l')
P(3568,3570,7,': Records',sprites=list(range(12)),keepx=58,box=(60,13,138,17),ibox=(58,8,145,28),**DARKPLATE)
P(3542,3544,8,': Card File',sprites=[0,1,2,3],keepx=26,box=(27,8,135,16),ibox=(26,3,140,26),**DARKPLATE)
P(3513,3515,9,': Done',sprites=[0,1,2,3,4],keepx=92,box=(94,9,120,16),ibox=(92,4,140,26),**DARKPLATE)
P(3513,3515,9,': Select Letter',sprites=list(range(5,21)),keepx=96,box=(97,1,138,16),ibox=(96,0,142,22),**DARKPLATE)
JOBS=J
# ---- code-drawn card-list labels (fixed rects in 3587 / 3611) ------------------------------
_BANDS=[(27,19),(51,18),(75,19),(99,20),(123,20),(169,22),(195,19)]
_LBL=[(0,3,51,'Light'),(0,59,51,'Water'),(0,115,51,'Darkness'),(0,171,51,'Fire'),(0,228,66,'Nature'),
      (1,0,40,'Cost'),(1,202,44,'Deck'),
      (2,4,81,'Creature'),(2,90,35,'Spell'),(2,130,92,'Double Breaker'),(2,225,70,'Blocker'),(2,300,113,'Power Attacker'),(2,416,72,'Slayer'),
      (3,3,114,'Evolution Creature'),(3,124,88,'S-Trigger Creature'),(3,219,131,'Other Ability Creature'),(3,353,95,'No Ability'),
      (4,4,104,'S-Trigger Spell'),(4,115,68,'Normal Spell'),
      (5,2,51,'Set 1'),(5,58,51,'Set 2'),(5,114,44,'Common'),(5,372,73,'Uncommon'),
      (6,2,51,'Set 3'),(6,58,51,'Set 4'),(6,115,97,'Promo'),(6,235,88,'Super Rare'),(6,329,71,'Very Rare'),(6,409,30,'Rare')]
def _cardlist(img):
    import gfx_build as _gb
    img=img.copy()
    for b,x,w,t in _LBL:
        y,h=_BANDS[b]; y-=1; h+=2
        sub=img[y:y+h,x:x+w].copy()
        img[y:y+h,x:x+w]=_gb.label(sub,t,{})
    return img
for _i in (3587,3611): J.append(('raw',_i,_cardlist))
JOBS=J
# ---- mana-curve tutorial picture (634) ---------------------------------------------------
def _erase(img,x,y,w,h,thr=150):
    import cv2, numpy as _np
    L=img[...,:3].astype(float)@[0.3,0.59,0.11]; m=_np.zeros(img.shape[:2],_np.uint8)
    m[y:y+h,x:x+w]=(L[y:y+h,x:x+w]>thr)*255; m=cv2.dilate(m,_np.ones((3,3),_np.uint8))
    out=img.copy(); out[...,:3]=cv2.inpaint(_np.ascontiguousarray(img[...,:3]),m,4,cv2.INPAINT_TELEA); return out
def _txt(img,x,y,w,h,t,font='semi',fill=(240,240,240),align='l',thr=150):
    import gfxtext, numpy as _np
    img=_erase(img,x-1,y-1,w+2,h+2,thr)
    st=dict(box=(0,0,w,h),fill_rows=_np.array([fill]),outline=_np.array([0,0,0]),sw=0)
    st=gfxtext.style(img[y:y+h,x:x+w]) or st
    st.update(box=(0,0,w,h),fill_rows=_np.array([fill]))
    out,_=gfxtext.render(t,w,h,st,font=font,align=align,layers=[])
    from PIL import Image as _I
    b=_I.fromarray(img); b.alpha_composite(_I.fromarray(out),(x,y)); return _np.array(b)
def _mana(img):
    img=_txt(img,28,9,46,20,'Deck',font='bi',thr=120)
    img=_txt(img,92,12,82,14,'Smooth Curve')
    img=_txt(img,323,12,40,14,'By Civ',align='c')
    img=_txt(img,42,41,80,17,'Mana Curve')
    img=_txt(img,21,69,32,11,'Cost')
    for x,y in [(165,82),(272,103),(380,123),(272,145),(191,165),(140,186),(59,207),(59,228),(59,249),(59,270)]:
        img=_erase(img,x-3,y,17,13)
    return img
J.append(('raw',634,_mana))
JOBS=J
# ---- counter suffix 枚 dropped; まで -> max ----------------------------------------------------
def _blank(x0,y0,x1,y1):
    def f(img):
        img=img.copy(); img[y0:y1,x0:x1]=0; return img
    return f
J.append(('raw',485,_blank(160,0,192,24)))
J.append(('raw',465,_blank(0,40,24,64)))
P(465,467,7,'max')
JOBS=J
# ---- GIM model textures ------------------------------------------------------------------
import gfx_build as _gb
def _G(i,ti,text,**o): J.append(('gim',i,ti,(lambda img,text=text,o=o: _gb.label(img,text,o))))
for _ti in (0,1): _G(503,_ti,'Untap Step',bg='inpaint',ibox=(6,8,164,32),box=(10,12,156,24),layers=[((0,0,0),2)],fill=(255,255,255))
_G(3333,5,'Round 1',bg=None,font='bi')
for _i,_ti in ((3333,6),(3336,7),(3339,6)): _G(_i,_ti,'Player',bg=None,font='bi')
_G(3339,5,'Free Duel',bg=None,font='bi')
def _hanusa(img):
    img=_gb.label(img,_cards[0]['name']['en'],dict(FACE,box=(30,11,92,9),ibox=(30,9,94,12)))
    return _gb.label(img,'Angel Command',dict(box=(36,23,72,5),ibox=(34,22,78,7),bg='inpaint_dark',layers=[((255,255,255),0)],fill=(0,0,0),font='bold'))
for _i in (3252,3255): J.append(('gim',_i,0,_hanusa))
JOBS=J
# ---- scrolling card-name lists behind deck select (3956 textures 1-3, 32 names each) --------
def _namelist(base):
    def f(img):
        import numpy as _np
        from PIL import Image as _I, ImageDraw as _D, ImageFont as _F
        bgc=tuple(int(v) for v in img[0,0]); h,w=img.shape[:2]
        L=img[...,:3].astype(int).sum(2); fg=tuple(int(v) for v in img.reshape(-1,4)[L.reshape(-1).argmax()])
        ss=4; c=_I.new('RGBA',(w*ss,h*ss),bgc); d=_D.Draw(c); fnt=_F.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf',7*ss)
        for r in range(h//8):
            k=base+r
            if k>=len(_cards): break
            t=_cards[k]['name']['en']
            while fnt.getlength(t)>(w-3)*ss and len(t)>4: t=t[:-2]+'…' if not t.endswith('…') else t[:-2]+'…'
            d.text((2*ss,(r*8+4)*ss),t,font=fnt,fill=fg,anchor='lm')
        return _np.array(c.resize((w,h),_I.LANCZOS))
    return f
for _ti in (1,2,3): J.append(('gim',3956,_ti,_namelist((_ti-1)*32)))
JOBS=J
# ---- 128x128 card tops (thumbnails / 3D cards), add00 60+k ----------------------------------
for k,c in enumerate(_cards):
    r=_race(k)
    if r<0: W(60+k,c['name']['en'],box=(30,12,92,9),ibox=(30,10,94,12),**FACE)
    else:
        W(60+k,c['name']['en'],box=(30,11,92,9),ibox=(30,8,94,13),**FACE)
        W(60+k,RACES[r-1],box=(36,23,72,5),ibox=(34,22,78,7),bg='inpaint_dark',layers=[((255,255,255),0)],fill=(0,0,0),font='bold')
JOBS=J
# ---- deck-tuning screen (3598 / PAT 3602), names atlas (3599 / PAT 3605), card list (3622 / PAT 3624) ----
_LBL3598=[e for e in _LBL if not (e[0] in (5,6) and e[1]>=200)]+[(3,467,45,'Deck')]
def _cardlist3598(img):
    import gfx_build as _gb
    img=img.copy()
    for b,x,w,t in _LBL3598:
        y,h=_BANDS[b]; y-=1; h+=2
        img[y:y+h,x:x+w]=_gb.label(img[y:y+h,x:x+w].copy(),t,{})
    return img
J.append(('raw',3598,_cardlist3598))
for _k in (0,1):
    P(3598,3602,_k,'Deck Edit',sprites=list(range(10)),keepx=50,box=(52,12,84,26),align='l')
    P(3598,3602,_k,'Deck',sprites=[10,11,12,13,14])
_N3605=['shobu','hakuoh','kokujo','mimi','rekuta','sayuki','kintaro','mikuni','gyujiro','makoto','toru','jabira','knight','katsuri','root','kabuto']
for _k,_n in enumerate(_N3605): P(3599,3605,_k,NAMES[_n],align='l')
for _k in range(4): P(3599,3605,16+_k,f'Series {_k+1}',align='l')
P(3622,3624,0,'Card List',sprites=[0,1,4],keepx=30,box=(32,20,104,22),align='l')
for _k,_t in ((9,'Card Name'),(10,'Card No.'),(11,'Rarity'),(19,'Set Qty')): P(3622,3624,_k,_t,align='l')
P(3622,3624,17,'Trade List',sprites=list(range(12)),keepx=37,box=(40,20,112,24),align='l',force_inplace=True)
P(3622,3624,17,'Slot',sprites=[12,13],box=(4,4,76,24),align='r',force_inplace=True)
P(3622,3624,17,'A',sprites=[14,15],box=(0,4,22,24),align='l',force_inplace=True); P(3622,3624,18,'B',sprites=[14,15],box=(0,4,22,24),align='l',force_inplace=True)
JOBS=J

ATLAS_OPTS[3599]=dict(shared_icon=False); ATLAS_OPTS[3622]=dict(shared_icon=False)
# ---- Duel Start! splash (645, palette banks animate it) ----------------------------------
P(645,647,0,'Duel',sprites=list(range(25)),font='bi',grad=[(255,255,150),(200,170,0)],layers=[W2,B2],opq=0,force_inplace=True,box=(40,10,300,92))
P(645,649,0,'Start!',sprites=list(range(25)),font='bi',grad=[(255,255,150),(200,170,0)],layers=[W2,B2],opq=0,force_inplace=True,box=(30,10,380,92))
JOBS=J
# ---- title logo subtitle (atlas 3974 / PAT 3976) ------------------------------------
import sys as _sys; pass; import logo as _logo
J.append(('fn',_logo.patch))
# ---- tiny Creature/Spell pills on preview card frames 366-375 --------------------------
import pills as _pills
J.extend(_pills.jobs())
# ---- title copyright line: 創作・著作物 -> Created by (atlas 3978) ------------------------
import copyright as _cr
J.append(('raw',3978,_cr.redraw))
