import json, struct, collections
P=r"C:\Users\mlxxz\Downloads\Ennaios_Stable (3)_by_MMDRuan_0847d3b62af080917de1a38525d2d2e3\Ennaios_Stable\Ennaios_Stable.pmx"
data=open(P,"rb").read()
d=json.load(open(r"D:\summer-pinellia\_pmxwork\model.json",encoding="utf-8"))
meta=d["meta"]; g=meta["globals"]; vsize=g[2]; add_uv=g[1]
bones=d["bones"]
def rd(p): return struct.unpack_from("<i",data,p)[0]
def rf(p): return struct.unpack_from("<f",data,p)[0]
def gidx(p,size):
    if size==1: v=data[p]; return (-1 if v==0xFF else v),p+1
    if size==2: v=struct.unpack_from("<H",data,p)[0]; return (-1 if v==0xFFFF else v),p+2
    return struct.unpack_from("<i",data,p)[0],p+4
p=d["vstart"]; V=[]
for i in range(rd(d["vstart"]-4)):
    pos=struct.unpack_from("<3f",data,p)
    p+=12+12+8+add_uv*16
    dt=data[p]; p+=1
    if dt==0:
        b0,p=gidx(p,vsize); b=[b0]; w=[1.0]
    elif dt==1:
        b0,p=gidx(p,vsize); b1,p=gidx(p,vsize); w0=rf(p); p+=4; b=[b0,b1]; w=[w0,1.0-w0]
    elif dt==2:
        b=[0]*4
        for k in range(4): b[k],p=gidx(p,vsize)
        w=list(struct.unpack_from("<4f",data,p)); p+=16
    elif dt==3:
        b0,p=gidx(p,vsize); b1,p=gidx(p,vsize); w0=rf(p); w1=rf(p); p+=8; p+=36; b=[b0,b1]; w=[w0,w1]
    elif dt==4:
        b=[0]*4
        for k in range(4): b[k],p=gidx(p,vsize)
        w=list(struct.unpack_from("<4f",data,p)); p+=16
    p+=4
    V.append((pos,b,w))
print("== LEG CORE left x 0.25..1.2, z -1.0..1.0, y 5..14 ==")
bands=collections.defaultdict(list)
for pos,b,w in V:
    x,y,z=pos
    if 0.25<x<1.2 and -1.0<z<1.0:
        bands[round(y*2)/2].append((pos,b,w))
for y in sorted(bands):
    if not (5.0<=y<=14.0): continue
    rows=bands[y]; cnt=collections.Counter(); lw=0.0
    for pos,b,w in rows:
        mx=max(range(len(b)),key=lambda k:w[k] if b[k]>=0 else -1); bn=b[mx]
        cnt[bones[bn]["name"] if bn>=0 else "?"]+=1
        lw+=sum(wi for bi,wi in zip(b,w) if bi in (8,9,10,12,13))
    print("y=%5.2f n=%4d legW=%.2f  %s"%(y,len(rows),lw/len(rows),dict(cnt.most_common(5))))
