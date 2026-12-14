import subprocess,re
def asm(lines, base, labels_ext={}):
    """Assemble list of PPC instruction strings at address base. 'bl SYMADDR' with absolute hex handled manually."""
    out=b''
    for i,l in enumerate(lines):
        pc=base+4*i
        m=re.match(r'\s*(bl|b)\s+0x([0-9a-fA-F]+)\s*$',l)
        if m:
            tgt=int(m.group(2),16); rel=(tgt-pc)&0x3ffffff
            assert -0x2000000<=tgt-pc<0x2000000
            op=0x48000000|rel|(1 if m.group(1)=='bl' else 0)
            out+=op.to_bytes(4,'big'); continue
        r=subprocess.run(['llvm-mc-18','-triple=powerpc-unknown-linux-gnu','-show-encoding'],input=l+'\n',capture_output=True,text=True)
        enc=re.search(r'encoding: \[([^\]]+)\]',r.stdout)
        if not enc: raise Exception(l+r.stderr)
        out+=bytes(int(x,0) for x in enc.group(1).split(','))
    return out
