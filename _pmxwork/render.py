import json, struct
from PIL import Image, ImageDraw
P=r"C:\Users\mlxxz\Downloads\Ennaios_Stable (3)_by_MMDRuan_0847d3b62af080917de1a38525d2d2e3\Ennaios_Stable\Ennaios_Stable.pmx"
data=open(P,"rb").read()
d=json.load(open(r"D:\summer-pinellia\_pmxwork\model.json",encoding="utf-8"))
meta=d["meta"]; g=meta["globals"]; vsize=g[2]; add_uv=g[1]
def rd(p): return struct.unpack_from("<i",data,p)[0]
def gidx(p,size):
    if size==1: v=data[p]; return (-1 if v==0xFF else v),p+1
    if size==2: v=struct.unpack_from("<H",data,p)[0]; return (-1 if v==0xFFFF else v),p+2
    return struct.unpack_from("<i",data,p)[0],p+4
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
print("tris",sc//3)
# material boundaries
mats=d["mats"]
print([(m[0].split("_")[-1],m[2]) for m in mats])
# faces per material = fc/3
W,H=700,820
Y0,Y1=-1.0,25.0
def T(x,y):
    return W/2 + x*(W/2)/7.5, H - (y-Y0)*(H/(Y1-Y0))
import numpy as np
img=Image.new("RGB",(W,H),(255,255,255)); dr=ImageDraw.Draw(img)
cols=[(120,130,170),(150,150,160),(170,140,120),(120,160,130),(200,180,120),(140,140,200),(230,200,170),(200,120,120)]
t=0
for mi,m in enumerate(mats):
    n=m[2]//3
    c=cols[mi%len(cols)]
    for k in range(n):
        a,b2,cc=idx[t*3:t*3+3]; t+=1
        pa,pb,pc=V[a],V[b2],V[cc]
        # front view: project x,y; skip back faces by z average? just draw all
        z=(pa[2]+pb[2]+pc[2])/3
        pts=[T(q[0],q[1]) for q in (pa,pb,pc)]
        shade=0.75+0.25*max(-1,min(1,-z/2))
        col=tuple(int(ch*shade) for ch in c)
        dr.polygon(pts,fill=col)
img.save(r"D:\summer-pinellia\_pmxwork\solid_front.png")
print("saved")
