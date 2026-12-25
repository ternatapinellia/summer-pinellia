import json, struct
P=r"C:\Users\mlxxz\Downloads\Ennaios_Stable (3)_by_MMDRuan_0847d3b62af080917de1a38525d2d2e3\Ennaios_Stable\Ennaios_Stable.pmx"
data=open(P,"rb").read()
d=json.load(open(r"D:\summer-pinellia\_pmxwork\model.json",encoding="utf-8"))
meta=d["meta"]; g=meta["globals"]; vsize=g[2]; add_uv=g[1]
def rd(p): return struct.unpack_from("<i",data,p)[0]
def rf(p): return struct.unpack_from("<f",data,p)[0]
def gidx(p,size):
    if size==1:
        v=data[p]; return (-1 if v==0xFF else v), p+1
    if size==2:
        v=struct.unpack_from("<H",data,p)[0]; return (-1 if v==0xFFFF else v), p+2
    return struct.unpack_from("<i",data,p)[0], p+4
p=d["vstart"]
verts=[]
for i in range(rd(d["vstart"]-4)):
    pos=struct.unpack_from("<3f",data,p); p+=12
    p+=12
    p+=8+add_uv*16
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
        b0,p=gidx(p,vsize); b1,p=gidx(p,vsize); w0=rf(p); w1=rf(p); p+=8
        p+=36; b=[b0,b1]; w=[w0,w1]
    elif dt==4:
        b=[0]*4
        for k in range(4): b[k],p=gidx(p,vsize)
        w=list(struct.unpack_from("<4f",data,p)); p+=16
    p+=4
    verts.append((pos,dt,b,w))
print("verts",len(verts))
ys=[v[0][1] for v in verts]; xs=[v[0][0] for v in verts]; zs=[v[0][2] for v in verts]
print("bounds x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f"%(min(xs),max(xs),min(ys),max(ys),min(zs),max(zs)))
bones=d["bones"]
# for key bones, weighted vertex stats
agg={}
for pos,dt,b,w in verts:
    for bi,wi in zip(b,w):
        if bi<0 or wi<=0: continue
        a=agg.setdefault(bi,{"n":0,"y0":1e9,"y1":-1e9,"x0":1e9,"x1":-1e9,"z0":1e9,"z1":-1e9,"wsum":0.0})
        a["n"]+=1
        a["y0"]=min(a["y0"],pos[1]); a["y1"]=max(a["y1"],pos[1])
        a["x0"]=min(a["x0"],pos[0]); a["x1"]=max(a["x1"],pos[0])
        a["z0"]=min(a["z0"],pos[2]); a["z1"]=max(a["z1"],pos[2])
        a["wsum"]+=wi
for bi in [4,7,8,9,10,11,12,13,14,15,16,17,18,19,20,183,184,186,187]:
    b=bones[bi]; a=agg.get(bi)
    print("%3d %-16s bonepos=(%.3f,%.3f,%.3f) n=%d y[%.2f,%.2f] x[%.2f,%.2f] z[%.2f,%.2f]"%(bi,b["name"],b["pos"][0],b["pos"][1],b["pos"][2],a["n"] if a else 0,a["y0"] if a else 0,a["y1"] if a else 0,a["x0"] if a else 0,a["x1"] if a else 0,a["z0"] if a else 0,a["z1"] if a else 0))
