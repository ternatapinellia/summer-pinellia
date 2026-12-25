import json, struct, collections
P=r"C:\Users\mlxxz\Downloads\Ennaios_Stable (3)_by_MMDRuan_0847d3b62af080917de1a38525d2d2e3\Ennaios_Stable\Ennaios_Stable.pmx"
data=open(P,"rb").read()
d=json.load(open(r"D:\summer-pinellia\_pmxwork\model.json",encoding="utf-8"))
meta=d["meta"]; g=meta["globals"]; vsize=g[2]; add_uv=g[1]
bones=d["bones"]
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
idx=struct.unpack_from("<%dH"%sc,data,p); p+=sc*vsize
mats=d["mats"]; t=0; tris=[]
for m in mats:
    n=m[2]//3; tris.append(idx[t*3:t*3+n*3]); t+=n
bodyverts=set()
for mi in (2,3):
    a=tris[mi]
    bodyverts.update(a)
print("body material verts:",len(bodyverts))
byband=collections.defaultdict(list)
for vi in bodyverts:
    x,y,z=V[vi]
    if x>0:  # left half (model left = +x)
        byband[round(y*4)/4].append((x,z))
print("LEFT half body: y, n, minx, count(|x|<0.12) [shared inner thigh/crotch], minz, maxz")
for y in sorted(byband):
    if 6<=y<=16:
        ps=byband[y]
        n0=sum(1 for x,z in ps if x<0.12)
        print("%5.2f n=%4d minx=%.3f near0=%3d z[%.2f,%.2f]"%(y,len(ps),min(x for x,z in ps),n0,min(z for x,z in ps),max(z for x,z in ps)))
