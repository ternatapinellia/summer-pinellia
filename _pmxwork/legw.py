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
nv=rd(d["vstart"]-4); p=d["vstart"]; V=[]
for i in range(nv):
    pos=struct.unpack_from("<3f",data,p); p+=12+12+8+add_uv*16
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
    bl=0.0
    for bi,wi in zip(b,w):
        if bi>=0 and bones[bi]["name"] in ("左足","右足","左ひざ","右ひざ","Bone_ThighT01_L","Bone_ThighT01_R"):
            bl+=wi
    V.append((pos,bl))
def hist(side, xlo, xhi):
    print("=== legW (sum of thigh/knee weights) by Y, x in [%.2f,%.2f] ==="%(xlo,xhi))
    bands=collections.defaultdict(list)
    for pos,bl in V:
        x,y,z=pos
        if xlo<=x<=xhi: bands[round(y*4)/4].append(bl)
    for y in sorted(bands):
        if not (-0.5<=y<=17.0): continue
        r=bands[y]; a=sum(r)/len(r)
        bar="#"*int(round(a*30))
        print("y=%6.2f n=%5d legW=%.3f %s"%(y,len(r),a,bar))
hist("L",0.30,1.10)
