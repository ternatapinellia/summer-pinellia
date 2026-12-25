import json, struct
from PIL import Image, ImageDraw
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
p=d["vstart"]; verts=[]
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
    verts.append((pos,b,w))
bones=d["bones"]
COL={8:(0,0,255),9:(255,0,0),10:(0,170,0),11:(255,0,255),
     14:(0,0,150),15:(150,0,0),16:(0,110,0),17:(150,0,150),
     4:(255,150,0),7:(160,0,255),13:(0,200,200),19:(0,140,140),
     3:(90,90,90),20:(120,120,120),1:(0,0,0)}
W=760; H=900
Y0,Y1=0.0,17.0
def T(x,y):
    sx=W/2 + x*(W/2)/7.5
    sy=H - (y-Y0)*(H/(Y1-Y0))
    return sx,sy
img=Image.new("RGB",(W,H),(255,255,255))
dr=ImageDraw.Draw(img)
for pos,b,w in verts:
    mx=max(range(len(b)),key=lambda k: w[k] if b[k]>=0 else -1)
    bi=b[mx]
    c=COL.get(bi,(205,205,205))
    sx,sy=T(pos[0],pos[1])
    if 0<=sx<W and 0<=sy<H: dr.point((sx,sy),c)
def seg(i,color,w=2):
    b=bones[i]; o=b["pos"]; t=b["to"]
    if t is None: return
    x0,y0=T(o[0],o[1]); x1,y1=T(o[0]+t[0],o[1]+t[1])
    dr.line((x0,y0,x1,y1),fill=color,width=w)
    dr.ellipse((x0-5,y0-5,x0+5,y0+5),outline=(0,0,0),width=2)
for i in [8,9,10,11]: seg(i,COL[i])
for i in [14,15,16,17]: seg(i,COL[i])
for i in [3,4,7]: seg(i,COL[i])
img.save(r"D:\summer-pinellia\_pmxwork\legs_color.png")
# stats: crotch detection - for y bands, distribution of x for body verts
import collections
print("y-band width (min|x| across verts, and gap check)")
bands=collections.defaultdict(list)
for pos,b,w in verts:
    y=pos[1]
    if 0<=y<=18: bands[round(y*2)/2].append(pos)
for y in sorted(bands):
    ps=bands[y]
    xs=sorted(p[0] for p in ps)
    n=len(xs)
    # find widest gap in x between -1.5..1.5
    gap=0; gx=None
    for a,b2 in zip(xs,xs[1:]):
        if -2.0<a<2.0 and (b2-a)>gap: gap=b2-a; gx=(a,b2)
    if 1.0<=y<=16.5 and n>50:
        print("y=%5.1f n=%4d x[%6.2f,%6.2f] maxgap=%.2f at %s"%(y,n,xs[0],xs[-1],gap,gx))
