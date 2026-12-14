import sys,subprocess,re,json
F=sys.argv[1]; pat=sys.argv[2] if len(sys.argv)>2 else ''
e=open(F,'rb').read()
off=lambda a:a-0x8009c600+0x99680
out=subprocess.run(['nm','-n','-S',F],capture_output=True,text=True).stdout
def render(b):
    s='';i=0
    while i<len(b):
        c=b[i]
        if c>=0x80 and c not in range(0xa0,0xe0):
            s+=b[i:i+2].decode('cp932','replace'); i+=2
        elif 0x20<=c<0x7f: s+=chr(c); i+=1
        else: s+='{%02x}'%c; i+=1
    return s
for l in out.splitlines():
    p=l.split()
    if len(p)==4 and p[3].startswith('mesgCtrlData') and re.search(pat,p[3]):
        a=int(p[0],16); n=int(p[1],16)
        print(p[3],n,render(e[off(a):off(a)+n]))
