import struct
P=r"C:\Users\mlxxz\Downloads\Ennaios_Stable (3)_by_MMDRuan_0847d3b62af080917de1a38525d2d2e3\Ennaios_Stable\Ennaios_Stable.pmx"
data=open(P,"rb").read()
def rd(p): 
    return struct.unpack_from("<i",data,p)[0]
p=4
ver=struct.unpack_from("<f",data,p)[0]; p+=4
gc=data[p]; p+=1
g=list(data[p:p+gc]); p+=gc
def rt(p):
    n=rd(p); return data[p+4:p+4+n].decode("utf-16-le","replace"), p+4+n
for _ in range(4):
    s,p=rt(p)
vc=rd(p); vstart=p+4
print("ver",ver,"g",g,"vc",vc,"vstart",vstart,"filelen",len(data))
def walk(H,t,b):
    q0=vstart
    for i in range(vc):
        q=q0+H
        if q>=len(data): return None
        dt=data[q]; q+=1
        if dt==0: q+=b
        elif dt==1: q+=2*b+4
        elif dt==2: q+=4*b+16
        elif dt==3: q+=2*b+4+36
        elif dt==4: q+=4*b+16
        else: return None
        q+=t
        q0=q
    return q0
found=[]
for H in range(32,97):
    for t in range(0,9):
        for b in (1,2,4):
            end=walk(H,t,b)
            if end is None or end>=len(data): continue
            fc=rd(end)
            if not (0<fc and fc%3==0): continue
            p2=end+4+fc*b
            if p2>=len(data): continue
            tc=rd(p2)
            if not (0<tc<400): continue
            pp=p2+4; ok=True; names=[]
            for _ in range(tc):
                if pp>=len(data): ok=False; break
                s,pp=rt(pp); names.append(s)
                if pp>=len(data): ok=False; break
            if ok and all(("." in n) or n.strip()=="" for n in names):
                found.append((H,t,b,end,fc,tc,names[:4]))
for f in found:
    print("H=%d t=%d b=%d endv=%d faces=%d tex=%d %s"%f)
print("candidates",len(found))
