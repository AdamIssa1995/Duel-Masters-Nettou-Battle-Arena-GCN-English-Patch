import sys,subprocess,struct
def dis(data,off,n,base=0):
    words=data[off:off+n*4]
    hexs=' '.join('0x%02x'%b for b in words)
    out=subprocess.run(['llvm-mc-18','--disassemble','-triple=powerpc-unknown-linux-gnu'],input=hexs,capture_output=True,text=True).stdout
    lines=[l for l in out.splitlines() if l.strip() and not l.strip().startswith('.')]
    for i,l in enumerate(lines): print(hex(base+off+i*4),l.strip())
