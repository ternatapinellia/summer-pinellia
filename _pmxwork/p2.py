import struct, sys, json
P=sys.argv[1]
data=open(P,"rb").read()
def rd(p): return struct.unpack_from("<i",data,p)[0]
def rf(p): return struct.unpack_from("<f",data,p)[0]
def ru8(p): return data[p]
class Cur:
    def __init__(self): self.p=0
def make_reader(p):
    return [p]
def rtext(p,enc):
    n=rd(p); return data[p+4:p+4+n].decode(enc,"replace"), p+4+n
p=4
ver=rf(p); p+=4
gc=data[p]; p+=1
g=list(data[p:p+gc]); p+=gc
enc="utf-16-le" if g[0]==0 else "utf-8"
vsize,txsize,msize,bsize,mosize,rsize=g[2:8]
meta={"version":ver,"globals":g,"index_sizes":[vsize,txsize,msize,bsize,mosize,rsize]}
for k in ("name_jp","name_en","comment_jp","comment_en"):
    s,p=rtext(p,enc); meta[k]=s
vc=rd(p); p+=4
vs=p
verts=[]
add_uv=g[1]
def gidx(p,size,signed=True):
    if size==1:
        v=data[p]
        if signed and v==0xFF: return -1,p+1
        return v,p+1
    if size==2:
        v=struct.unpack_from("<H",data,p)[0]
        if signed and v==0xFFFF: return -1,p+2
        return v,p+2
    v=struct.unpack_from("<i",data,p)[0]
    return v,p+4
for i in range(vc):
    pos=struct.unpack_from("<3f",data,p); p+=12
    nrm=struct.unpack_from("<3f",data,p); p+=12
    uv=struct.unpack_from("<2f",data,p); p+=8
    p+=add_uv*16
    dt=data[p]; p+=1
    if dt==0:
        b0,p=gidx(p,vsize); bv=[b0]; w=[1.0]
    elif dt==1:
        b0,p=gidx(p,vsize); b1,p=gidx(p,vsize); w0=rf(p); p+=4; bv=[b0,b1]; w=[w0,1.0-w0]
    elif dt==2:
        bv=[0,0,0,0]
        for k in range(4): bv[k],p=gidx(p,vsize)
        w=list(struct.unpack_from("<4f",data,p)); p+=16
    elif dt==3:
        b0,p=gidx(p,vsize); b1,p=gidx(p,vsize)
        w0=rf(p); w1=rf(p); p+=8
        c=struct.unpack_from("<3f",data,p); p+=12
        r0=struct.unpack_from("<3f",data,p); p+=12
        r1=struct.unpack_from("<3f",data,p); p+=12
        bv=[b0,b1]; w=[w0,w1]
    elif dt==4:
        bv=[0,0,0,0]
        for k in range(4): bv[k],p=gidx(p,vsize)
        w=list(struct.unpack_from("<4f",data,p)); p+=16
    else:
        raise Exception("dt %d at vert %d"%(dt,i))
    p+=4 # edge scale
    verts.append((pos,dt,tuple(bv),tuple(w)))
print("parsed verts",len(verts),"p",p,file=sys.stderr)
sc=rd(p); p+=4
faces=struct.unpack_from("<%dH"%sc,data,p); p+=sc*vsize
tc=rd(p); p+=4
texs=[]
for _ in range(tc):
    s,p=rtext(p,enc); texs.append(s)
mc=rd(p); p+=4
mats=[]
for _ in range(mc):
    nj,p=rtext(p,enc); ne,p=rtext(p,enc)
    p+=16+12+4+12+1+16+4
    p+=txsize*2; p+=1
    tf=data[p]; p+=1
    if tf==0: p+=txsize
    else: p+=1
    mm,p=rtext(p,enc)
    fc=rd(p); p+=4
    mats.append((nj,ne,fc))
print("faces",sc//3,"materials",len(mats),file=sys.stderr)
bc=rd(p); p+=4
bones=[]
for _ in range(bc):
    nj,p=rtext(p,enc); ne,p=rtext(p,enc)
    pos=struct.unpack_from("<3f",data,p); p+=12
    parent,p=gidx(p,bsize)
    layer=rd(p); p+=4
    flags=struct.unpack_from("<H",data,p)[0]; p+=2
    tb=None; to=None
    if flags & 1: tb,p=gidx(p,bsize)
    else: to=struct.unpack_from("<3f",data,p); p+=12
    inh=None
    if flags & (0x100|0x200):
        ip,p=gidx(p,bsize); iw=rf(p); p+=4; inh=(ip,iw)
    fx=None
    if flags & 0x400: fx=struct.unpack_from("<3f",data,p); p+=12
    ax=None
    if flags & 0x800:
        a=struct.unpack_from("<3f",data,p); p+=12
        b2=struct.unpack_from("<3f",data,p); p+=12
        ax=(a,b2)
    ek=None
    if flags & 0x2000: ek=rd(p); p+=4
    ik=None
    if flags & 0x20:
        tg,p=gidx(p,bsize); lp=rd(p); p+=4; la=rf(p); p+=4; lc=rd(p); p+=4; links=[]
        for _ in range(lc):
            lb,p=gidx(p,bsize); hl=data[p]; p+=1; lim=None
            if hl:
                lim=(struct.unpack_from("<3f",data,p),struct.unpack_from("<3f",data,p+12)); p+=24
            links.append((lb,lim))
        ik={"target":tg,"loop":lp,"angle":la,"links":links}
    bones.append({"i":len(bones),"name":nj,"en":ne,"pos":pos,"parent":parent,"layer":layer,"flags":flags,"tb":tb,"to":to,"inh":inh,"fx":fx,"ax":ax,"ek":ek,"ik":ik})
print("bones",len(bones),"p",p,file=sys.stderr)
json.dump({"meta":meta,"texs":texs,"mats":mats,"bones":bones,"vstart":vs,"pend":p},open(sys.argv[2],"w",encoding="utf-8"),ensure_ascii=False)
print("OK json",sys.argv[2])
