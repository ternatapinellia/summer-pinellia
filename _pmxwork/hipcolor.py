# -*- coding: utf-8 -*-
import json, struct, io
from PIL import Image, ImageDraw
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

def mainbone(b,w):
    best=-1; bw=-1
    for bi,wi in zip(b,w):
        if bi>=0 and wi>bw: bw=wi; best=bi
    return best
def cat(bi):
    if bi<0: return "none"
    n=bones[bi]["name"]
    if bi in (8,9,10,11): return "legL"
    if bi in (14,15,16,17): return "legR"
    if bi in (12,13): return "legLtwist"
    if bi in (18,19): return "legRtwist"
    if bi in (4,7): return "pelvis"
    if n.startswith("Bone_Dress"): return "coat"
    if bi in (5,6): return "butt"
    if bi in (3,2,1,0): return "spine"
    if bi in (20,21,22): return "upper"
    return "other"
COL={"legL":(230,40,40),"legR":(40,40,230),"legLtwist":(255,150,40),"legRtwist":(180,120,255),
     "pelvis":(160,0,200),"coat":(255,225,60),"butt":(0,150,90),"spine":(120,120,120),
     "upper":(200,200,200),"other":(235,235,235),"none":(255,255,255)}
W,H=1000,1000
x0,x1=-2.6,2.6; y0,y1=5.0,17.5
def T(x,y): return (x-x0)/(x1-x0)*W, H-(y-y0)/(y1-y0)*H
img=Image.new("RGB",(W,H),(255,255,255)); dr=ImageDraw.Draw(img)
cnt={}
t=0
for mi,m in enumerate(mats):
    n=m[2]//3
    for k in range(n):
        a,bb,cc=idx[t*3:t*3+3]; t+=1
        pa,pb,pc=V[a],V[bb],V[cc]
        zmean=(pa[0][2]+pb[0][2]+pc[0][2])/3.0
        if zmean>0.35: continue
        cats=[cat(mainbone(*V[q][1:])) for q in (a,bb,cc)]
        # pick the category of the majority
        cats.sort(key=cats.count, reverse=True)
        c=cats[0]
        cnt[c]=cnt.get(c,0)+1
        dr.polygon([T(V[q][0][0],V[q][0][1]) for q in (a,bb,cc)],fill=COL[c],outline=(110,110,110))
for bi in (8,9,10,14,15,16,4,7,13,19):
    b=bones[bi]; x,y=T(b["pos"][0],b["pos"][1])
    dr.ellipse((x-7,y-7,x+7,y+7),fill=(0,0,0))
lx,ly=20,20
for c in ["legL","legR","legLtwist","legRtwist","pelvis","coat","butt","spine","upper","other"]:
    dr.rectangle((lx,ly,lx+26,ly+16),fill=COL[c],outline=(0,0,0))
    dr.text((lx+32,ly+3),"%s (%d tris)"%(c,cnt.get(c,0)),fill=(0,0,0))
    ly+=22
img.save(r"D:\summer-pinellia\_pmxwork\hipcolor.png")
out=io.open(r"D:\summer-pinellia\_pmxwork\_hipcolor.txt","w",encoding="utf-8")
for k,v in sorted(cnt.items(), key=lambda kv:-kv[1]): out.write("%s %d\n"%(k,v))
out.close()
print("saved")
