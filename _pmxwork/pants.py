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
sc=rd(p); p+=4
idx=struct.unpack_from("<%dH"%sc,data,p); p+=sc*vsize
mats=d["mats"]; t=0; tris=[]
for m in mats:
    n=m[2]//3; tris.append(idx[t*3:t*3+n*3]); t+=n
LEG={8,9,10,11,12,13}
PELV={4,7}
solo=set()
for mi in (2,3):
    a=tris[mi]
    for k in range(0,len(a),3): solo.update((a[k],a[k+1],a[k+2]))
print("pants-ish verts (Body mats):",len(solo))
print("y  n  legShare  pelvShare  otherShare   top3")
bands=collections.defaultdict(list)
for vi in solo:
    pos,b,w=V[vi]
    x,y,z=pos
    if 0.15<x<1.9 and -1.7<z<1.2:
        bands[round(y*2)/2].append((pos,b,w))
for y in sorted(bands):
    if not (8.0<=y<=18.0): continue
    rows=bands[y]; n=len(rows); cnt=collections.Counter(); leg=0.0; pel=0.0
    for pos,b,w in rows:
        dct={}
        for bi,wi in zip(b,w):
            if bi>=0 and wi>=0.05: dct[bones[bi]["name"]]=dct.get(bones[bi]["name"],0.0)+wi
        for k,v in dct.items(): cnt[k]+=v/n
        leg+=sum(wi for bi,wi in zip(b,w) if bi in LEG)
        pel+=sum(wi for bi,wi in zip(b,w) if bi in PELV)
    print("%5.2f %3d %8.2f %9.2f %9.2f  %s"%(y,n,leg/n,pel/n,(n-max(leg,0))/n,{k:round(v,2) for k,v in cnt.most_common(4)}))
