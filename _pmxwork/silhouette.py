import json, struct
P=r"C:\Users\mlxxz\Downloads\Ennaios_Stable (3)_by_MMDRuan_0847d3b62af080917de1a38525d2d2e3\Ennaios_Stable\Ennaios_Stable.pmx"
data=open(P,"rb").read()
d=json.load(open(r"D:\summer-pinellia\_pmxwork\model.json",encoding="utf-8"))
meta=d["meta"]; g=meta["globals"]; vsize=g[2]; add_uv=g[1]
def rd(p): return struct.unpack_from("<i",data,p)[0]
p=d["vstart"]; V=[]
for i in range(rd(d["vstart"]-4)):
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
idx=struct.unpack_from("<%dH"%sc,data,p)
# body material index 3 (Body.004) + Body01 index 2
mats=d["mats"]
t=0
tris_by_mat=[]
for mi,m in enumerate(mats):
    n=m[2]//3
    tris_by_mat.append(idx[t*3:t*3+n*3]); t+=n
body=[]
for mi in (2,3):
    a=tris_by_mat[mi]
    for k in range(0,len(a),3): body.append((a[k],a[k+1],a[k+2]))
print("body tris",len(body))
# scan y bands, check coverage near x=0 for z<0.8 (front/side pants)
import math
def seg_hits(poly, y):
    xs=[]
    for (x1,y1,z1),(x2,y2,z2) in zip(poly,poly[1:]+poly[:1]):
        if (y1<=y<y2) or (y2<=y<y1):
            tt=(y-y1)/(y2-y1)
            xs.append((x1+tt*(x2-x1), z1+tt*(z2-z1)))
    return xs
for yq in [9.0,10.0,10.5,11.0,11.5,12.0,12.5,13.0,13.5,14.0,14.5,15.0]:
    xs=[]
    for a,b,c in body:
        poly=[V[a],V[b],V[c]]
        zs=[q[2] for q in poly]
        if min(zs)<0.6:  # near/front shells only
            for x,z in seg_hits(poly,yq):
                if abs(x)<0.9: xs.append(x)
    if not xs: print(yq,"no hits"); continue
    xs.sort()
    print("y=%5.2f  hits=%4d  x range [%.3f, %.3f]  near0=%d"%(yq,len(xs),xs[0],xs[-1],sum(1 for x in xs if abs(x)<0.10)))
