import json, struct, collections
P=r"C:\Users\mlxxz\Downloads\Ennaios_Stable (3)_by_MMDRuan_0847d3b62af080917de1a38525d2d2e3\Ennaios_Stable\Ennaios_Stable.pmx"
data=open(P,"rb").read()
d=json.load(open(r"D:\summer-pinellia\_pmxwork\model.json",encoding="utf-8"))
meta=d["meta"]; g=meta["globals"]; vsize=g[2]; add_uv=g[1]
def rd(p): return struct.unpack_from("<i",data,p)[0]
p=d["vstart"]; V=[]
for i in range(rd(d["vstart"]-4)):
    pos=struct.unpack_from("<3f",data,p); V.append(pos)
    p+=12+12+8+add_uv*16
    dt=data[p]; p+=1
    if dt==0: p+=vsize
    elif dt==1: p+=2*vsize+4
    elif dt==2: p+=4*vsize+16
    elif dt==3: p+=2*vsize+8+36
    elif dt==4: p+=4*vsize+16
    p+=4
# body only |x|<2.4
bands=collections.defaultdict(list)
for x,y,z in V:
    if abs(x)<2.4:
        bands[round(y*4)/4].append(x)
print("y, n(|x|<2.4), near0(|x|<0.12), min|x|, max|x|")
for y in sorted(bands):
    if not (8<=y<=18.5): continue
    xs=bands[y]; n0=sum(1 for x in xs if abs(x)<0.12)
    print("%5.2f n=%4d near0=%3d min|x|=%.3f max|x|=%.3f"%(y,len(xs),n0,min(abs(x) for x in xs),max(abs(x) for x in xs)))
