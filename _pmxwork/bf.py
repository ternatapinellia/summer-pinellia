import struct
P=r"C:\Users\mlxxz\Downloads\Ennaios_Stable (3)_by_MMDRuan_0847d3b62af080917de1a38525d2d2e3\Ennaios_Stable\Ennaios_Stable.pmx"
data=open(P,"rb").read()
def rd(p): return struct.unpack_from("<i",data,p)[0]
p=4
ver=struct.unpack_from("<f",data,p)[0]; p+=4
gc=data[p]; p+=1
g=list(data[p:p+gc]); p+=gc
def rt(p):
    n=rd(p); return data[p+4:p+4+n].decode("utf-16-le","replace"), p+4+n
for _ in range(4):
    s,p=rt(p)
vc=rd(p); vstart=p+4
print("ver",ver,"g",g,"vc",vc,"vstart",vstart)
vsize=g[2]
def parse(H,b):
    q0=vstart
    for i in range(vc):
        q=q0+H
        if q>=len(data): return ("oob",i,q0)
        dt=data[q]; q+=1
        if dt==0: q+=b
        elif dt==1: q+=2*b+4
        elif dt==2: q+=4*b+16
        elif dt==3: q+=2*b+8+36
        elif dt==4: q+=4*b+16
        else: return ("bad",i,q0)
        q0=q
    return ("ok",q0,None)
succ=[]
for H in range(32,97):
    for b in (1,2,4):
        r=parse(H,b)
        if r[0]=="ok":
            end=r[1]
            fc=rd(end)
            p2=end+4+fc*vsize
            tc=rd(p2)
            texs=[]; pp=p2+4; ok=False
            if 0<tc<300 and fc>0 and fc%3==0:
                for _ in range(tc):
                    s,pp=rt(pp); texs.append(s)
                ok=all("." in s for s in texs)
            succ.append((H,b,end,fc,tc,ok,texs[:3]))
for s in succ:
    print("H=%d b=%d end=%d faces=%d tex=%d texok=%s %s"%(s[0],s[1],s[2],s[3],s[4],s[5],s[6]))
print("successes",len(succ))
print("--- dt walk H=64 b=2 ---")
q0=vstart
for i in range(14):
    q=q0+64
    dt=data[q]; q+=1
    print("v%-2d off=%-5d dt=%-3d"%(i,q0,dt))
    if dt==0: q+=2
    elif dt==1: q+=6
    elif dt==2: q+=8+16
    elif dt==3: q+=4+8+36
    elif dt==4: q+=8+16
    else:
        print("   BAD stop"); break
    q0=q
