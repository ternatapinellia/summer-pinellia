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
p=d["vstart"]; pts=[]
for i in range(rd(d["vstart"]-4)):
    pos=struct.unpack_from("<3f",data,p)
    p+=12+12+8+add_uv*16
    dt=data[p]; p+=1
    if dt==0: p+=vsize
    elif dt==1: p+=2*vsize+4
    elif dt==2: p+=4*vsize+16
    elif dt==3: p+=2*vsize+8+36
    elif dt==4: p+=4*vsize+16
    p+=4
    pts.append(pos)
bones=d["bones"]
W=700; H=760
imin,imax=0,26
def T(x,y): 
    sx=W/2 + x*(W/2)/7.0
    sy=H - (y-imin)*(H/(imax-imin))
    return sx,sy
img=Image.new("RGB",(W,H),(255,255,255))
dr=ImageDraw.Draw(img)
for pos in pts:
    sx,sy=T(pos[0],pos[1])
    dr.point((sx,sy),(200,200,200))
def seg(b,color,w=2):
    o=b["pos"]; t=b["to"] if b["to"] is not None else None
    if t is None: return
    x0,y0=T(o[0],o[1]); x1,y1=T(o[0]+t[0],o[1]+t[1])
    dr.line((x0,y0,x1,y1),fill=color,width=w)
    dr.ellipse((x0-4,y0-4,x0+4,y0+4),outline=color,width=2)
for i in [8,9,10,11,12,13]:
    seg(bones[i],(0,0,255))
for i in [14,15,16,17,18,19]:
    seg(bones[i],(255,0,0))
for i in [3,4,7,20,21,0,1,2]:
    seg(bones[i],(0,160,0))
    o=bones[i]["pos"]; sx,sy=T(o[0],o[1]); dr.ellipse((sx-3,sy-3,sx+3,sy+3),outline=(0,160,0))
dr.line((0,T(0,14.318)[1],W,T(0,14.318)[1]),fill=(255,180,0),width=1)
dr.line((0,T(0,7.643)[1],W,T(0,7.643)[1]),fill=(150,150,255),width=1)
img.save(r"D:\summer-pinellia\_pmxwork\front.png")
print("saved")
