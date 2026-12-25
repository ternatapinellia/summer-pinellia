# -*- coding: utf-8 -*-
import json, struct, collections
P=r"C:\Users\mlxxz\Downloads\Ennaios_Stable (3)_by_MMDRuan_0847d3b62af080917de1a38525d2d2e3\Ennaios_Stable\Ennaios_Stable.pmx"
data=open(P,"rb").read()
d=json.load(open(r"D:\summer-pinellia\_pmxwork\model.json",encoding="utf-8"))
meta=d["meta"]; g=meta["globals"]; vsize=g[2]; add_uv=g[1]
bones=d["bones"]
def rd(p): return struct.unpack_from("<i",data,p)[0]
def rf(p): return struct.unpack_from("<f",data,p)[0]
def gidx(p,size):
    if size==1:
        v=data[p]; return (-1 if v==0xFF else v),p+1
    if size==2:
        v=struct.unpack_from("<H",data,p)[0]; return (-1 if v==0xFFFF else v),p+2
    return struct.unpack_from("<i",data,p)[0],p+4
nv=rd(d["vstart"]-4)
p=d["vstart"]; V=[]
for i in range(nv):
    pos=struct.unpack_from("<3f",data,p); p+=12+12+8+add_uv*16
    dt=data[p]; p+=1
    if dt==0:
        b0,p=gidx(p,vsize); b=[b0]; w=[1.0]
    elif dt==1:
        b0,p=gidx(p,vsize); b1,p=gidx(p,vsize); w0=rf(p); p+=4; b=[b0,b1]; w=[w0,1.0-w0]
    elif dt==2 or dt==4:
        b=[0]*4
        for k in range(4): b[k],p=gidx(p,vsize)
        w=list(struct.unpack_from("<4f",data,p)); p+=16
    elif dt==3:
        b0,p=gidx(p,vsize); b1,p=gidx(p,vsize); w0=rf(p); w1=rf(p); p+=8+36; b=[b0,b1]; w=[w0,w1]
    p+=4
    main=-1
    if b:
        mx=max(w); 
        for k,wi in enumerate(w):
            if wi==mx and b[k]>=0: main=b[k]; break
    V.append((pos,main))

print("verts",len(V))
ys=[v[0][1] for v in V]
print("Y range %.3f .. %.3f"%(min(ys),max(ys)))
xs=[v[0][0] for v in V]
print("X range %.3f .. %.3f"%(min(xs),max(xs)))

groups=collections.defaultdict(list)
for pos,main in V:
    if main<0: continue
    groups[bones[main]["name"]].append(pos)

print()
print("--- bone-ownership groups (top 40 by count) ---")
for name,cnt in sorted(((k,len(v)) for k,v in groups.items()), key=lambda t:-t[1])[:40]:
    pts=groups[name]
    ymin=min(p[1] for p in pts); ymax=max(p[1] for p in pts)
    xmin=min(p[0] for p in pts); xmax=max(p[0] for p in pts)
    print("%-34s n=%6d  Y %7.3f..%7.3f  X %7.3f..%7.3f"%(name,cnt,ymin,ymax,xmin,xmax))
