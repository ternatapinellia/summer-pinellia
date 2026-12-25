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
idx=struct.unpack_from("<%dH"%sc,data,p)
mats=d["mats"]; t=0; tris=[]
for m in mats:
    n=m[2]//3; tris.append(idx[t*3:t*3+n*3]); t+=n
def report(mi,label):
    vs=set(tris[mi]); print("=== mat",mi,label,"verts",len(vs),"===")
    bands=collections.defaultdict(list)
    for vi in vs:
        x,y,z=V[vi][0]
        if x>0.10: bands[round(y*2)/2].append((x,y,z,V[vi][1],V[vi][2]))
    for y in sorted(bands):
        if not (11.5<=y<=17.0): continue
        rows=bands[y]; cnt=collections.Counter()
        for x,yy,z,b,w in rows:
            for bi,wi in zip(b,w):
                if bi>=0 and wi>=0.05: cnt[bones[bi]["name"]]+=wi/len(rows)
        print("%5.2f n=%3d  %s"%(y,len(rows),{k:round(v,2) for k,v in cnt.most_common(5)}))
report(3,"Body.004")
report(2,"Body01.004")
