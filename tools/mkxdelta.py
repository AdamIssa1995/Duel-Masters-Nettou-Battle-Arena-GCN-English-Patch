"""Write a VCDIFF (xdelta3-compatible) patch from a list of (offset, bytes) writes, without needing the source file.
Every target window copies its own range from the source and ADDs the replaced bytes."""
import struct
WIN=1<<23
def vint(n):
    out=[n&0x7f]; n>>=7
    while n: out.append(0x80|(n&0x7f)); n>>=7
    return bytes(reversed(out))
def write(path,total,writes):
    # flatten writes into sorted non-overlapping runs (later writes win)
    writes=sorted(writes,key=lambda w:w[0]); runs=[]
    for off,b in writes:
        if runs and off<runs[-1][0]+len(runs[-1][1]):
            po,pb=runs[-1]; pb=bytearray(pb)
            end=max(po+len(pb),off+len(b)); pb.extend(b'\0'*(end-po-len(pb))); pb[off-po:off-po+len(b)]=b; runs[-1]=(po,bytes(pb))
        else: runs.append((off,bytes(b)))
    assert runs[-1][0]+len(runs[-1][1])<=total
    f=open(path,'wb'); f.write(b'\xd6\xc3\xc4\x00\x00')
    ri=0
    for ws in range(0,total,WIN):
        wl=min(WIN,total-ws); we=ws+wl
        data=bytearray(); inst=bytearray(); addr=bytearray(); pos=ws
        while ri<len(runs) and runs[ri][0]<we:
            o,b=runs[ri]; o2=max(o,ws); e=min(o+len(b),we)
            if o2>pos: inst+=b'\x13'+vint(o2-pos); addr+=vint(pos-ws)
            inst+=b'\x01'+vint(e-o2); data+=b[o2-o:e-o]; pos=e
            if o+len(b)>we: break
            ri+=1
        if pos<we: inst+=b'\x13'+vint(we-pos); addr+=vint(pos-ws)
        body=vint(wl)+b'\x00'+vint(len(data))+vint(len(inst))+vint(len(addr))+data+inst+addr
        f.write(b'\x01'+vint(wl)+vint(ws)+vint(len(body))+body)
    f.close()
