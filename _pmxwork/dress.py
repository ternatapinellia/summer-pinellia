import json, struct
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
idx=struct.unpack_from("<%dH"%sc,data,p)
print("name,pos,parent,quat tail, y-range of weighted verts")
bones=d["bones"]
for b in bones:
    if "Dress" in b["name"] or "ThighT" in b["name"] or "Knee" in b["name"] or "Pelvis" in b["name"]:
        print("%3d %-20s pos=(%6.2f,%6.2f,%6.2f) par=%3d tail_o=%s parname=%s"%(b["i"],b["name"],b["pos"][0],b["pos"][1],b["pos"][2],b["parent"],None if b["to"] is None else [round(x,3) for x in b["to"]],bones[b["parent"]]["name"] if b["parent"]>=0 else "root"))
