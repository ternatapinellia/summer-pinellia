# -*- coding: utf-8 -*-
import json, struct, collections, io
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
p=d["vstart"]; V=[]
for i in range(rd(d["vstart"]-4)):
    pos=struct.unpack_from("<3f",data,p)
    p+=12+12+8+add_uv*16
    dt=data[p]; p+=1
    if dt==0:
        b0,p=gidx(p,vsize); b=[b0]; w=[1.0]
    elif dt==1:
        b0,p=gidx(p,vsize); b1,p=gidx(p,vsize); w0=rf(p); p+=4; b=[b0,b1]; w=[w0,1.0-w0]
    elif dt in (2,4):
        b=[0]*4
        for k in range(4): b[k],p=gidx(p,vsize)
        w=list(struct.unpack_from("<4f",data,p)); p+=16
    elif dt==3:
        b0,p=gidx(p,vsize); b1,p=gidx(p,vsize); w0=rf(p); w1=rf(p); p+=8+36; b=[b0,b1]; w=[w0,w1]
    p+=4
    V.append((pos,b,w))
sc=rd(p); p+=4
idx=struct.unpack_from("<%dH"%sc,data,p); p+=sc*vsize
mats=d["mats"]; t=0; tris=[]
for m in mats:
    n=m[2]//3; tris.append(idx[t*3:t*3+n*3]); t+=n
out=io.open(r"D:\summer-pinellia\_pmxwork\_diag.txt","w",encoding="utf-8")
W=out.write
# --- 1. what Y range does each leg bone primarily own (x>0 side)?
groups=collections.defaultdict(list)
for pos,b,w in V:
    mx=max(w)
    for k,wi in enumerate(w):
        if wi==mx and b[k]>=0:
            groups[bones[b[k]]["name"]].append(pos); break
W("=== 1. vertex-Y per bone group (left side x>0 only) ===\n")
for i in (8,9,10,11,12,13,7,4,5):
    nm=bones[i]["name"]; pts=[q for q in groups.get(nm,[]) if q[0]>0.05]
    if pts:
        W("%-20s idx=%3d n=%5d Y %7.3f .. %7.3f   X %6.3f..%6.3f\n"%(nm,i,len(pts),min(q[1] for q in pts),max(q[1] for q in pts),min(q[0] for q in pts),max(q[0] for q in pts)))
    else:
        W("%-20s idx=%3d n=0\n"%(nm,i))
# --- 2. crotch: front view of body materials, does a gap exist at x~0 ?
body=set()
for mi in (2,3):
    a=tris[mi]
    for k in range(0,len(a),3):
        body.add(a[k]); body.add(a[k+1]); body.add(a[k+2])
W("\n=== 2. front-view x-extent per Y band (body mats, tris whose min z < 0.9) ===\n")
def cross(poly,yq):
    r=[]
    for (x1,y1,z1),(x2,y2,z2) in zip(poly,poly[1:]+poly[:1]):
        if (y1<=yq<y2) or (y2<=yq<y1):
            tt=(yq-y1)/(y2-y1); r.append((x1+tt*(x2-x1), z1+tt*(z2-z1)))
    return r
W("  Y      nPts   maxPosX   maxNegX   gapAt0(none|yes)  spanL   spanR\n")
for k in range(70,300):
    yq=k*0.1
    xs=[]; left=[]; right=[]
    for mi in (2,3):
        a=tris[mi]
        for j in range(0,len(a),3):
            vi=[a[j],a[j+1],a[j+2]]
            poly=[V[q][0] for q in vi]
            if min(q[2] for q in poly)<0.9:
                for x,z in cross(poly,yq):
                    xs.append(x)
                    if x>0: right.append(x)
                    elif x<0: left.append(x)
    if not xs: 
        W("%6.2f     0\n"%yq); continue
    near=sum(1 for x in xs if abs(x)<0.10)
    W("%6.2f %6d  %8.3f  %8.3f   %-6s  %6.3f %6.3f\n"%(yq,len(xs),max(right) if right else 0,min(left) if left else 0,("yes" if near==0 else "none"),min(right) if right else 0,max(left) if left else 0))
out.close()
print("ok")
