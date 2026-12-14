import sys,re
def scan(path, minchars=4, limit=None, start=0, end=None):
    d=open(path,'rb').read()[start:end]
    i=0;n=len(d);out=[]
    while i<n:
        j=i;chars=0;jp=0
        while j<n:
            b=d[j]
            if 0x20<=b<0x7f: j+=1;chars+=1;continue
            if (0x81<=b<=0x9f or 0xe0<=b<=0xfc) and j+1<n and 0x40<=d[j+1]<=0xfc and d[j+1]!=0x7f:
                j+=2;chars+=1;jp+=1;continue
            if 0xa1<=b<=0xdf: j+=1;chars+=1;jp+=1;continue
            break
        if jp>=2 and chars>=minchars:
            try: s=d[i:j].decode('cp932')
            except: s=None
            if s: out.append((start+i,s))
            i=j
        else: i=max(j,i+1) if j>i else i+1
    return out
if __name__=='__main__':
    p=sys.argv[1]; st=int(sys.argv[2],0) if len(sys.argv)>2 else 0; en=int(sys.argv[3],0) if len(sys.argv)>3 else None
    r=scan(p,start=st,end=en)
    print(len(r),'strings')
    for o,s in r[:int(__import__('os').environ.get('LIM','40'))]: print(hex(o),s)
