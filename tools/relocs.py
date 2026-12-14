"""Index main.elf relocations so any pointer to an address can be repointed in main.dol."""
import struct
def load(elfpath):
    e=open(elfpath,'rb').read()
    shoff=struct.unpack('>I',e[0x20:0x24])[0]; shnum=struct.unpack('>H',e[0x30:0x32])[0]
    secs=[struct.unpack('>10I',e[shoff+i*40:shoff+i*40+40]) for i in range(shnum)]
    symtab=[s for s in secs if s[1]==2][0]
    syms=[struct.unpack('>IIIBBH',e[symtab[4]+i*16:symtab[4]+i*16+16]) for i in range(symtab[5]//16)]
    index={}
    for s in secs:
        if s[1]!=4: continue  # SHT_RELA
        tgt=secs[s[7]]  # info = section being relocated
        if not (tgt[2] & 2): continue  # SHF_ALLOC
        for i in range(s[5]//12):
            off,info,add=struct.unpack('>IIi',e[s[4]+i*12:s[4]+i*12+12])
            sym=syms[info>>8]; typ=info&0xff
            val=(sym[1]+add)&0xffffffff
            index.setdefault(val,[]).append((off,typ))
    return index
R_ADDR32=1; R_ADDR16_LO=4; R_ADDR16_HI=5; R_ADDR16_HA=6; R_SDA21=109; R_REL24=10
def repoint(dol,index,old,new):
    n=0
    for off,typ in index.get(old,[]):
        if typ==R_ADDR32: dol.w32(off,new)
        elif typ==R_ADDR16_LO: dol.write(off,struct.pack('>H',new&0xffff))
        elif typ==R_ADDR16_HA: dol.write(off,struct.pack('>H',((new+0x8000)>>16)&0xffff))
        elif typ==R_ADDR16_HI: dol.write(off,struct.pack('>H',(new>>16)&0xffff))
        else: raise Exception('reloc type %d at %x'%(typ,off))
        n+=1
    return n
