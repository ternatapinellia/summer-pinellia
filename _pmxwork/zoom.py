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
mats=d["mats"]; t=0; tris=[]
for m in mats:
    n=m[2]//3; tris.append(idx[t*3:t*3+n*3]); t+=n
W,H=900,900
x0,x1=-2.2,2.2; y0,y1=6.0,17.0
def T(x,y): return (x-x0)/(x1-x0)*W, H-(y-y0)/(y1-y0)*H
img=Image.new("RGB",(W,H),(255,255,255)); dr=ImageDraw.Draw(img)
# draw only body mats (2,3); no capes? draw all to see
cols={(2):(160,200,255),(3):(255,190,160)}
for mi in (2,3):
    a=tris[mi]
    for k in range(0,len(a),3):
        pa,pb,pc=V[a[k]],V[a[k+1]],V[a[k+2]]
        dr.polygon([T(q[0],q[1]) for q in (pa,pb,pc)],fill=cols[mi],outline=(120,120,120))
# mark bones
bones=d["bones"]
def mark(i,c,label):
    b=bones[i]; x,y=T(b["pos"][0],b["pos"][1]); dr.ellipse((x-9,y-9,x+9,y+9),fill=c,outline=(0,0,0),width=2); dr.text((x+12,y-8),label,fill=(0,0,0))
for i,c,l in [(3,(255,0,0),"腰"),(4,(0,160,0),"下半身"),(7,(160,0,255),"Pelvis"),(8,(0,0,255),"左足"),(9,(0,110,0),"左ひざ"),(10,(255,140,0),"左足首"),(13,(0,200,200),"ThighT"),(12,(255,0,150),"KneeA")]:
    mark(i,c,l)
img.save(r"D:\summer-pinellia\_pmxwork\hip_zoom.png")
print("ok")
