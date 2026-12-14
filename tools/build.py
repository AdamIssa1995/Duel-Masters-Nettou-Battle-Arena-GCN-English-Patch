"""Build patched main.dol / menu.rel / battle.rel from translation/script JSON.
usage: build.py script.json outdir"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import paths
import sys,json,struct,re,os
sys.path.insert(0,os.path.dirname(__file__)); pass
from dol import Dol; import relocs, relfile, font as fontmod; from asm import asm
SRC=paths.EXTRACTED
FONT=paths.FONT
CARD_BASE=0x8009d458; CARD_REC=0x104; NCARDS=306; CARD_POOL_START=0x136c8; CARD_POOL_END=0x24708
MSG_HDR=0x800e7118; NEW_SEC=0x801bbf20
CARD_LINE=int(os.environ.get('CARD_LINE','255'))   # font units per card-text line
MSG_LINE=int(os.environ.get('MSG_LINE','500'))     # font units per message line
FNT=fontmod.Font(FONT)
warnings=[]
ASCII_MAP={'’':"'",'‘':"'",'“':'"','”':'"','—':'-','–':'-','…':'...',' ':' ','é':'e'}
def clean(s):
    for k,v in ASCII_MAP.items(): s=s.replace(k,v)
    return s
def enc(s):
    """text with {xx} control codes -> bytes"""
    s=clean(s); b=b''; i=0
    while i<len(s):
        if s[i]=='{' and re.match(r'\{[0-9a-f]{2}\}',s[i:i+4]): b+=bytes([int(s[i+1:i+3],16)]); i+=4
        else: b+=s[i].encode('cp932'); i+=1
    return b
def width(s): return sum(FNT.char_width(c) for c in clean(s))
def wrap_words(text,limit,var_w=60):
    """greedy word wrap by font width; {09}{xx} variables count as var_w"""
    out=[];line=''
    for w in text.split(' '):
        cand=(line+' '+w) if line else w
        mw=width(re.sub(r'\{09\}\{..\}','',cand))+var_w*len(re.findall(r'\{09\}',cand))-0
        mw-=0
        if mw>limit and line: out.append(line); line=w
        else: line=cand
    out.append(line); return out
# ---------- cards ----------
def card_text(s):
    if not s: return s
    paras=s.split('\n') if '\n' in s else s.split('↓')
    lines=[]
    for p in paras:
        if p=='': lines.append(''); continue
        lines+=wrap_words(p,CARD_LINE,0)
    # game copies text in 2-byte units: every line must have even byte length
    fixed=[]
    for l in lines:
        b=l.encode('cp932')
        if len(b)%2: l+=' '
        fixed.append(l)
    return '↓'.join(fixed)
def even(s):
    return s+' ' if len(s.encode('cp932'))%2 else s

def fill_jp(sc):
    """The public script has no Japanese text: read the original card strings and message codes
    back from the user's own disc (files/main.elf, which matches main.dol)."""
    elf=open(SRC+'/files/main.elf','rb').read(); off=lambda a:a-0x8009c600+0x99680
    cb=off(0x8009d458); cd=elf[cb:cb+0x24708]
    F=['number','name','text','flavor','short_name']
    for i,c in enumerate(sc['cards']):
        ptrs=struct.unpack('>5I',cd[i*0x104:i*0x104+20])
        for f,p in zip(F,ptrs): c[f].setdefault('jp',cd[p:cd.index(b'\0',p)].decode('cp932'))
    def render(b):
        s='';i=0
        while i<len(b):
            ch=b[i]
            if ch>=0x80 and not (0xa0<=ch<0xe0): s+=b[i:i+2].decode('cp932','replace'); i+=2
            elif 0x20<=ch<0x7f: s+=chr(ch); i+=1
            else: s+='{%02x}'%ch; i+=1
        return s
    for m in sc['messages']:
        if 'jp' not in m:
            a=int(m['addr'],16); m['jp']=render(elf[off(a):off(a)+m['size']].rstrip(b'\0'))

def build(script_path,outdir):
    sc=json.load(open(script_path)); fill_jp(sc)
    dol=Dol(SRC+'/sys/main.dol'); idx=relocs.load(SRC+'/files/main.elf')
    newsec=bytearray()
    def alloc_new(b,align=1):
        while (len(newsec))%align: newsec.append(0)
        a=NEW_SEC+len(newsec); newsec.extend(b); return a
    # cards
    F=['number','name','text','flavor','short_name']
    pool=bytearray(); ptrs=[]
    for c in sc['cards']:
        row=[]
        for f in F:
            en=c[f]['en'].strip(); jp=c[f]['jp']
            if f=='number': en=''  # drawn from a digit texture that only maps full-width SJIS digits: keep the original
            if en:
                s=card_text(en) if f in('text','flavor') else even(en)
                b=s.encode('cp932')
            else: b=jp.encode('cp932')
            row.append(b+b'\0'+(b'\0' if (len(b)+1)%2 else b''))
        ptrs.append(row)
    room=CARD_POOL_END-CARD_POOL_START; cur=CARD_POOL_START; spill=0
    for i,row in enumerate(ptrs):
        for j,b in enumerate(row):
            if cur+len(b)<=CARD_POOL_END:
                dol.write(CARD_BASE+cur,b); o=cur; cur+=len(b)
            else:
                a=alloc_new(b,2); o=a-CARD_BASE; spill+=len(b)
            dol.w32(CARD_BASE+i*CARD_REC+4*j,o)
    dol.write(CARD_BASE+cur,b'\0'*(CARD_POOL_END-cur))
    print('cards: pool used',cur-CARD_POOL_START,'/',room,'spilled',spill)
    # messages
    msgs=sc['messages']; region_start=min(int(m['addr'],16) for m in msgs)
    region_end=max(int(m['addr'],16)+m['size'] for m in msgs)
    cur=region_start; spill=0
    for m in msgs:
        old=int(m['addr'],16)
        b=enc(msg_layout(m)) if m['en'].strip() else dol.read(old,m['size']).rstrip(b'\0')
        b+=b'\0'*(4-len(b)%4)
        if cur+len(b)<=region_end: dol.write(cur,b); new=cur; cur+=len(b)
        else: new=alloc_new(b,4); spill+=len(b)
        if new!=old:
            n=relocs.repoint(dol,idx,old,new)
            if n==0: warnings.append('message %s has no references'%m['id'])
    dol.write(cur,b'\0'*(region_end-cur))
    print('messages: region',region_end-region_start,'used',cur-region_start,'spilled',spill)
    # characters (fixed fields)
    for c in sc['characters']:
        base=0x800e7d30+c['id']*0x54
        for f,o,n in (('name',0,0x15),('nick',0x15,0x15)):
            en=c[f]['en'].strip()
            if en:
                b=en.encode('cp932')
                if len(b)>=n: warnings.append('character %d %s too long'%(c['id'],f)); b=b[:n-1]
                dol.write(base+o,b+b'\0'*(n-len(b)))
    # deck descriptions (fixed 214-byte records)
    for dk in sc.get('decks',[]):
        en=dk['en'].strip()
        if en:
            import textwrap  # deck info box wraps every 16 two-byte units: pre-wrap and pad lines to 32 bytes
            ls=textwrap.wrap(en,30); en=''.join(l.ljust(32) for l in ls[:-1])+ls[-1]
            if len(ls)>4: warnings.append('deck %s description has %d lines'%(dk['id'],len(ls)))
            b=enc(en); assert len(b)<=dk['max_bytes'],dk['id']
            a=int(dk['addr'],16); dol.write(a,b+b'\0'*(dk['max_bytes']+1-len(b)))
    # loose strings
    rels={'menu':bytearray(open(SRC+'/files/menu.rel','rb').read()),'battle':bytearray(open(SRC+'/files/battle.rel','rb').read())}
    relobj={k:relfile.Rel(v) for k,v in rels.items()}
    for s in sc['strings']:
        en=s['en']
        if not en.strip(): continue
        b=enc(en); a=int(s['addr'],16)
        if s['file']=='main':
            if len(b)<=s['bytes']: dol.write(a,b+b'\0'*(s['bytes']-len(b)))
            else:
                new=alloc_new(b+b'\0',4)
                if relocs.repoint(dol,idx,a,new)==0: warnings.append('main string %s unreferenced'%s['addr'])
        else:
            r=rels[s['file']]
            if len(b)<=s['bytes']: r[a:a+s['bytes']]=b+b'\0'*(s['bytes']-len(b))
            else:
                ro=relobj[s['file']]
                sec=[i for i,(o,l,x) in enumerate(ro.secs) if l and o<=a<o+l][0]
                new=alloc_new(b+b'\0',4)
                if ro.retarget_to_main(sec,a-ro.secs[sec][0],new)==0: warnings.append('%s string %s unreferenced'%(s['file'],s['addr']))
    # code patches
    patch_code(dol)
    # fntcgInit failsafe: if the font-string pool is still full, hand out a shared dummy slot instead of NULL
    DUMMY=alloc_new(bytes(64),32); H=0x800257d0
    assert dol.read(0x8000abec,4)==asm(['li 8,0'],0x8000abec)
    hi=((DUMMY+0x8000)>>16)&0xffff; lo=(DUMMY&0xffff)-(0x10000 if DUMMY&0x8000 else 0)
    dol.write(H,asm(['lis 8,0x%x'%hi,'addi 8,8,%d'%lo,'b 0x8000abf0'],H)); dol.write(0x8000abec,asm(['b 0x%x'%H],0x8000abec))
    if os.environ.get('DIAG'): diag_code(dol,alloc_new(bytes(16+64*16),16))
    # new section + arena
    if newsec:
        n=dol.add_data_section(NEW_SEC,newsec)
        lo=(NEW_SEC+n+31)&~31
        dol.write(0x80051fd4,bytes.fromhex('60000000'))           # always use __ArenaLo constant
        assert dol.read(0x80052020,4)==asm(['bl 0x80053198'],0x80052020)
        dol.write(0x80052020,bytes.fromhex('60000000'))           # skip the debug-monitor path that lowers ArenaLo to the stack top (would overlap our section)
        dol.write(0x80051fd8,asm(['lis 3,0x%x'%(((lo+0x8000)>>16)&0xffff),'addi 3,3,%d'%((lo&0xffff)-(0x10000 if lo&0x8000 else 0))],0x80051fd8))
        print('new section',hex(NEW_SEC),'size',n,'arena lo',hex(lo))
    os.makedirs(outdir+'/sys',exist_ok=True); os.makedirs(outdir+'/files',exist_ok=True)
    dol.save(outdir+'/sys/main.dol')
    # Enter Name letter grid (menu.rel 0x8720): keep the original fixed-width lock so full-width letters line up with the cursor
    LOCK=0x800257e0
    dol.write(LOCK,asm(['slwi 0,4,2','add 3,3,0','lwz 3,108(3)','lhz 0,24(3)','ori 0,0,8','sth 0,24(3)','blr'],LOCK))
    mm=[x for x in relobj['menu'].imps if x[0]==0][0][1]; hit=[r for r in mm if r[0]==1 and r[1]==0x8720 and r[2]==10]
    assert len(hit)==1 and hit[0][4]==0x8000b444; hit[0][4]=LOCK
    dol.save(outdir+'/sys/main.dol')
    for k,v in rels.items():
        ro=relobj[k]; ro.d[:ro.relOff]=v[:ro.relOff]
        open(outdir+'/files/%s.rel'%k,'wb').write(ro.build())
    for w in warnings: print('WARN',w)
def msg_layout(m):
    """auto-wrap English message text. Keeps explicit {05}/{02}{04} codes; terminator copied from Japanese."""
    jp=m['jp']; term=re.search(r'((?:\{0[1248]\})+)$',jp); term=(term.group(1) if term else '{01}')+'{00}'
    en=m['en'].strip()
    if re.search(r'\{0[1248]\}\{00\}$',en): return en  # already laid out with its terminator ({09}{00} alone is a name placeholder)
    pages=re.split(r'\{02\}\{04\}',en); outp=[]
    for p in pages:
        lines=[]
        for para in re.split(r'\{05\}|\n',p):
            lines+=wrap_words(para.strip(),MSG_LINE)
        outp.append('{05}'.join(lines))
        if len(lines)>3: warnings.append('message %s has a page with %d lines'%(m['id'],len(lines)))
    return '{02}{04}'.join(outp)+term
def patch_code(dol):
    dol.write(0x8000b454,bytes.fromhex('60000000'))  # fntcgSizeLockSet: never lock to fixed width
    H=0x8002526c  # apCardDebugDisp (unused) -> message VWF hook
    hook=['stwu 1,-128(1)','mflr 12','stw 12,132(1)','stw 0,8(1)','stw 4,12(1)','stw 5,16(1)','stw 6,20(1)','stw 7,24(1)','stw 8,28(1)',
    'stw 9,32(1)','stw 10,36(1)','stw 11,40(1)','mfcr 12','stw 12,44(1)','stfd 0,48(1)','stfd 1,56(1)','stfd 2,64(1)','stfd 3,72(1)','stfd 4,80(1)',
    'mr 3,30','li 4,0','bl 0x8000b268','fctiwz 1,1','stfd 1,96(1)','lwz 3,100(1)','lwz 4,12(1)','add 3,4,3',
    'lwz 0,8(1)','lwz 5,16(1)','lwz 6,20(1)','lwz 7,24(1)','lwz 8,28(1)','lwz 9,32(1)','lwz 10,36(1)','lwz 11,40(1)',
    'lfd 0,48(1)','lfd 1,56(1)','lfd 2,64(1)','lfd 3,72(1)','lfd 4,80(1)','lwz 12,44(1)','mtcr 12','lwz 12,132(1)','mtlr 12','addi 1,1,128','blr']
    dol.write(H,asm(hook,H))
    for site in (0x8002c9b8,0x8002cba4):
        assert dol.read(site,4)==bytes.fromhex('7c641a14')
        dol.write(site,asm(['bl 0x%x'%H],site))
    # objcbAlloc: menu/story pools (<512 objects) get 192 extra objects, since English text uses more per-character
    # font objects. The duel scene's 512-object pool is left alone: its heap is tight, and the extra 25 KB made
    # card-info texture loads fail (NULL in spcgInitAdd -> freeze when browsing the hand).
    O=H+len(hook)*4
    objhook=['mr 0,4','cmpwi 4,512','bgelr','addi 0,4,192','blr']
    assert O+len(objhook)*4<=0x800253e4
    dol.write(O,asm(objhook,O))
    assert dol.read(0x8000b49c,4)==asm(['mr 0,4'],0x8000b49c)
    dol.write(0x8000b49c,asm(['bl 0x%x'%O],0x8000b49c))
    # fntcgSysInit: every scene gets 128 font-string objects. English strings (Deck Tuning's scrolling card names,
    # card text in previews) ran out, and fntcgInit then writes through NULL (crash at 0x8000ac20). Give every scene
    # except the duel (objcb pool exactly 512, tight heap) 4x as many: 36 bytes each, ~14 KB.
    F=0x80025800
    dol.write(F,asm(['mr 30,3','lwz 0,2564(31)','cmpwi 0,512','beqlr','slwi 30,3,2','blr'],F))
    assert dol.read(0x8000aa38,4)==asm(['mr 30,3'],0x8000aa38)
    dol.write(0x8000aa38,asm(['bl 0x%x'%F],0x8000aa38))
    # card info: allow up to 31 two-byte units per line (we pre-wrap English ourselves)
    assert dol.read(0x80025c6c,4)==asm(['cmpwi 11,14'],0x80025c6c)
    dol.write(0x80025c6c,asm(['cmpwi 11,31'],0x80025c6c))
def diag_code(dol,T):
    """Diagnostic build only: record per-pool size / peak objects used / failed gets in a table at T.
    T+0 entries used, +4 current entry, +8 total failures, +12 caller of last failed objcbGet; entries (size, peak, fails, font peak) 16 bytes each from T+16."""
    hi=((T+0x8000)>>16)&0xffff; lo=(T&0xffff)-(0x10000 if T&0x8000 else 0)
    LT=['lis 6,0x%x'%hi,'addi 6,6,%d'%lo]
    D=0x80025654  # apCtNmlDebugDisp (unused)
    O=dol.read(0x8000b49c,4); o=int.from_bytes(O,'big'); objO=0x8000b49c+((o&0x3fffffc)^0x2000000)-0x2000000
    A=['mflr 11','bl 0x%x'%objO,'mtlr 11']+LT+['lwz 7,0(6)','cmpwi 7,63','bgelr','mulli 8,7,16','addi 8,8,16','add 8,8,6',
       'stw 0,0(8)','li 9,0','stw 9,4(8)','stw 9,8(8)','stw 9,12(8)','addi 7,7,1','stw 7,0(6)','stw 8,4(6)','blr']
    a=D; dol.write(a,asm(A,a)); b=a+len(A)*4
    B=['stw 0,2572(5)']+LT+['lwz 7,4(6)','cmpwi 7,0','beqlr','lwz 8,4(7)','cmpw 0,8','blelr','stw 0,4(7)','blr']
    dol.write(b,asm(B,b)); c=b+len(B)*4
    C=LT+['mflr 9','stw 9,12(6)','lwz 9,8(6)','addi 9,9,1','stw 9,8(6)','li 3,0','lwz 7,4(6)','cmpwi 7,0','beqlr','lwz 8,8(7)','addi 8,8,1','stw 8,8(7)','blr']
    dol.write(c,asm(C,c)); g=c+len(C)*4
    # fntcg used-count peak -> entry+12 (max without branches)
    G=['stw 5,2560(29)']+LT+['lwz 7,4(6)','lwz 8,12(7)','subf 9,8,5','srawi 10,9,31','andc 9,9,10','add 8,8,9','stw 8,12(7)','b 0x8000abb4']
    dol.write(g,asm(G,g)); assert g+len(G)*4<=0x800257d0
    assert dol.read(0x8000abb0,4)==asm(['stw 5,2560(29)'],0x8000abb0); dol.write(0x8000abb0,asm(['b 0x%x'%g],0x8000abb0))
    dol.write(0x8000b49c,asm(['bl 0x%x'%a],0x8000b49c))
    assert dol.read(0x8000b96c,4)==asm(['stw 0,2572(5)'],0x8000b96c); dol.write(0x8000b96c,asm(['b 0x%x'%b],0x8000b96c))
    assert dol.read(0x8000b97c,4)==asm(['li 3,0'],0x8000b97c); dol.write(0x8000b97c,asm(['b 0x%x'%c],0x8000b97c))
    print('DIAG table at',hex(T),'objO',hex(objO))
if __name__=='__main__': build(sys.argv[1],sys.argv[2])
