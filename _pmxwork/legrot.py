# -*- coding: utf-8 -*-
import json, struct, math, io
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

SUB={8,9,10,11,12,13}
hip=bones[8]["pos"]
def rotx(ang):
    c,s=math.cos(ang),math.sin(ang)
    return c,s
c,s=rotx(math.radians(35.0))
def xf(pt,w):
    dx,dy,dz=pt[0]-hip[0],pt[1]-hip[1],pt[2]-hip[2]
    # rotate about X axis (side-swing out) blended
    ry=c*dy-s*dz; rz=s*dy+c*dz
    return (hip[0]+w*dx+(1-w)*dx, hip[1]+ w*ry+(1-w)*dy, hip[2]+ w*rz+(1-w)*dz)
def legw(b,w):
    return sum(wi for bi,wi in zip(b,w) if bi in SUB)
V2=[]
for pos,b,w in V:
    wl=legw(b,w)
    V2.append(xf(pos,wl))
W,H=760,900
Y0,Y1=-1.0,25.5
def T(x,y): return W/2 + x*(W/2)/8.0, H - (y-Y0)*(H/(Y1-Y0))
def draw(verts,dx):
    img=Image.new("RGB",(W,H),(255,255,255)); dr=ImageDraw.Draw(img)
    t2=0
    for mi,m in enumerate(mats):
        n=m[2]//3
        for k in range(n):
            a,bb,cc=idx[t2*3:t2*3+3]; t2+=1
            pa,pb,pc=verts[a],verts[bb],verts[cc]
            zmean=(pa[2]+pb[2]+pc[2])/3
            if zmean>0.8: continue
            sh=0.72+0.28*max(-1.0,min(1.0,-zmean/2.0))
            base=(150,170,190)
            wl=legw(*V[t2-1][1:]) if False else 0
            col=tuple(int(ch*sh) for ch in base)
            dr.polygon([T(q[0],q[1]) for q in (pa,pb,pc)],fill=col)
    # bone marks: hip / knee / ankle
    for bi,c in ((8,(255,0,0)),(9,(0,120,255)),(10,(0,160,0)),(3,(255,150,0)),(7,(160,0,255))):
        b=bones[bi]; x,y=T(b["pos"][0],b["pos"][1])
        dr.ellipse((x-8,y-8,x+8,y+8),fill=c,outline=(0,0,0),width=2)
    for yv in (13.874,14.318,7.643,1.200):
        yy=T(0,yv)[1]; dr.line((0,yy,W,yy),fill=(200,200,200),width=1)
        dr.text((6,yy-12),"y=%.2f"%yv,fill=(90,90,90))
    return img
VO=[x[0] for x in V]
a=draw(VO,0); b2=draw(V2,0)
canvas=Image.new("RGB",(W*2+10,H),(255,255,255))
canvas.paste(a,(0,0)); canvas.paste(b2,(W+10,0))
canvas.save(r"D:\summer-pinellia\_pmxwork\legrot_test.png")
print("saved")


