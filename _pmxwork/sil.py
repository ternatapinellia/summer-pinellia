# -*- coding: utf-8 -*-
import json, struct, collections
P=r"C:\Users\mlxxz\Downloads\Ennaios_Stable (3)_by_MMDRuan_0847d3b62af080917de1a38525d2d2e3\Ennaios_Stable\Ennaios_Stable.pmx"
data=open(P,"rb").read()
d=json.load(open(r"D:\summer-pinellia\_pmxwork\model.json",encoding="utf-8"))
meta=d["meta"]; g=meta["globals"]; vsize=g[2]; add_uv=g[1]
bones=d["bones"]
def rd(p): return struct.unpack_from("<i",data,p)[0]
nv=rd(d["vstart"]-4); p=d["vstart"]; V=[]
add_uv=g[1]
for i in range(nv):
    V.append(struct.unpack_from("<3f",data,p))
    p+=12+12+8+add_uv*16
    dt=data[p]; p+=1
    if dt==0: p+=vsize
    elif dt==1: p+=2*vsize+4
    elif dt==2: p+=4*vsize+16
    elif dt==3: p+=2*vsize+8+36
    elif dt==4: p+=4*vsize+16
    p+=4
sc=rd(p); p+=4
idx=struct.unpack_from("<%dH"%sc,data,p); p+=sc*vsize
mats=d["mats"]; t=0; tris=[]
for m in mats:
    n=m[2]//3; tris.append(idx[t*3:t*3+n*3]); t+=n
sc=collections.defaultdict(list)
for mi in (2,3):
    for vi in set(tris[mi]):
        x,y,z=V[vi]
        if abs(x)<2.0 and 8<=y<=18:
            sc[round(y*4)/4].append((x,z,mi))
print("Y    n   maxHalfX  zmin  zmax  (torso only |x|<2)")
for y in sorted(sc):
    ps=sc[y]
    hw=max(abs(x) for x,z,mi in ps)
    print("%6.2f %4d  %.3f   %.2f %.2f"%(y,len(ps),hw,min(z for x,z,mi in ps),max(z for x,z,mi in ps)))
