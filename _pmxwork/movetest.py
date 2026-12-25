# -*- coding: utf-8 -*-
import json, struct, math, collections, io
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
LSUB={8,9,10,11,12,13}
RSUB={14,15,16,17,18,19}
hipL=bones[8]["pos"]; hipR=bones[14]["pos"]
def disp(pos,bw,side):
    if side=="L": sub=LSUB; hip=hipL
    else: sub=RSUB; hip=hipR
    wl=sum(wi for bi,wi in zip(bw[0],bw[1]) if bi in sub)
    if wl<=0.0: return 0.0
    ang=math.radians(35.0)
    c,s=math.cos(ang),math.sin(ang)
    dx,dy,dz=pos[0]-hip[0],pos[1]-hip[1],pos[2]-hip[2]
    ry=c*dy-s*dz; rz=s*dy+c*dz
    nlen=math.sqrt((wl*dx+(1-wl)*dx)**2+(wl*ry+(1-wl)*dy-dy)**2+(wl*rz+(1-wl)*dz-dz)**2)
    return nlen
out=io.open(r"D:\summer-pinellia\_pmxwork\_movetest.txt","w",encoding="utf-8")
bands=collections.defaultdict(list)
for pos,b,w in V:
    dd=disp(pos,(b,w),"L")
    bands[round(pos[1]*4)/4].append(dd)
out.write("=== mean displacement of mesh when LEFT leg bones rotate 35 deg ===\n")
out.write("   Y      n    meanDisp  maxDisp\n")
for y in sorted(bands):
    if not (3.0<=y<=17.0): continue
    r=bands[y]
    out.write("%7.2f %5d  %8.3f  %8.3f\n"%(y,len(r),sum(r)/len(r),max(r)))
out.close()
print("ok")

