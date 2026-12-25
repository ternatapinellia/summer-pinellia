import json, struct
from PIL import Image, ImageDraw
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
idx=struct.unpack_from("<%dH"%sc,data,p); p+=sc*vsize
W,H=900,1050
Y0,Y1=-1.0,25.5
def T(x,y): return W/2 + x*(W/2)/8.2, H - (y-Y0)*(H/(Y1-Y0))
img=Image.new("RGB",(W,H),(245,245,245)); dr=ImageDraw.Draw(img)
mats=d["mats"]; t=0
for mi,m in enumerate(mats):
    n=m[2]//3
    for k in range(n):
        a,b,c=idx[t*3:t*3+3]; t+=1
        pa,pb,pc=V[a],V[b],V[c]
        dr.polygon([T(*q[:2]) for q in (pa,pb,pc)],fill=(190,195,200))
bones=d["bones"]
def seg(i,col,w=3):
    b=bones[i]; o=b["pos"]; tt=b["to"]
    x0,y0=T(o[0],o[1])
    if tt is None: x1,y1=x0,y0
    else: x1,y1=T(o[0]+tt[0],o[1]+tt[1])
    dr.line((x0,y0,x1,y1),fill=col,width=w)
    dr.ellipse((x0-6,y0-6,x0+6,y0+6),outline=(0,0,0),width=2)
for i in [8,9,10]: seg(i,(0,60,255))
for i in [14,15,16]: seg(i,(255,40,40))
for i in [3,4]: seg(i,(0,170,60))
for i in [20,21,22,58,59]: seg(i,(120,70,0),2)
for y in (13.874,14.318,12.0,7.643):
    yy=T(0,y)[1]; dr.line((0,yy,W,yy),fill=(150,150,150),width=1)
    dr.text((6,yy-12),"y=%.2f"%y,fill=(60,60,60))
img.save(r"D:\summer-pinellia\_pmxwork\overlay.png")
print("ok")
