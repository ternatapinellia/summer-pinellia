import struct, sys, json
class R:
    def __init__(self,d): self.d=d; self.p=0
    def u8(self):
        v=self.d[self.p]; self.p+=1; return v
    def i32(self):
        v=struct.unpack_from("<i",self.d,self.p)[0]; self.p+=4; return v
    def f32(self):
        v=struct.unpack_from("<f",self.d,self.p)[0]; self.p+=4; return v
    def vec(self,n): return [self.f32() for _ in range(n)]
    def text(self,enc):
        n=self.i32(); raw=self.d[self.p:self.p+n]; self.p+=n
        return raw.decode(enc,"replace")
    def idx(self,size,signed=True):
        if size==1:
            v=self.d[self.p]; self.p+=1
            if signed and v==0xFF: return -1
            return v
        if size==2:
            v=struct.unpack_from("<H",self.d,self.p)[0]; self.p+=2
            if signed and v==0xFFFF: return -1
            return v
        v=struct.unpack_from("<i",self.d,self.p)[0]; self.p+=4; return v
def parse(path):
    data=open(path,"rb").read(); r=R(data)
    sig=data[0:4].decode("ascii","replace"); assert sig=="PMX ", sig
    r.p=4
    version=r.f32(); gcount=r.u8(); g=[r.u8() for _ in range(gcount)]
    enc="utf-16-le" if g[0]==0 else "utf-8"; add_uv=g[1]
    vindex, tindex, mindex, bindex, moindex, rindex = g[2:8]
    meta={"version":version,"globals":g,"add_uv":add_uv,"add_uv_raw":g, "index_sizes":{"vertex":vindex,"texture":tindex,"material":mindex,"bone":bindex,"morph":moindex,"rigid":rindex}}
    meta["name_jp"]=r.text(enc); meta["name_en"]=r.text(enc)
    meta["comment_jp"]=r.text(enc); meta["comment_en"]=r.text(enc)
    vc=r.i32(); verts=[]
    for _ in range(vc):
        pos=r.vec(3); nrm=r.vec(3); uv=r.vec(2)
        for _ in range(add_uv): r.vec(4)
        dt=r.u8()
        if dt==0: b=[r.idx(vindex)]; w=[1.0]
        elif dt==1: b=[r.idx(vindex),r.idx(vindex)]; w1=r.f32(); w=[w1,1.0-w1]
        elif dt==2: b=[r.idx(vindex) for _ in range(4)]; w=r.vec(4)
        elif dt==3: b=[r.idx(vindex),r.idx(vindex)]; w=[r.f32(),r.f32()]; r.vec(3); r.vec(3); r.vec(3)
        elif dt==4: b=[r.idx(vindex) for _ in range(4)]; w=r.vec(4)
        else: raise Exception("dt %d at %d"%(dt,r.p))
        verts.append((pos,dt,b,w))
    meta["vcount"]=vc
    sc=r.i32()
    for _ in range(sc): r.idx(vindex,signed=False)
    meta["indices"]=sc
    tc=r.i32(); meta["textures"]=[r.text(enc) for _ in range(tc)]
    mc=r.i32(); mats=[]
    for _ in range(mc):
        nm=r.text(enc); en=r.text(enc); r.vec(4); r.vec(3); r.f32(); r.vec(3); r.u8(); r.vec(4); r.f32()
        r.idx(tindex); r.idx(tindex); r.u8(); tf=r.u8()
        if tf==0: r.idx(tindex)
        else: r.u8()
        r.text(enc); fc=r.i32(); mats.append((nm,en,fc))
    meta["materials"]=mats
    bc=r.i32(); bones=[]
    for _ in range(bc):
        nm=r.text(enc); en=r.text(enc); pos=r.vec(3); parent=r.idx(bindex); layer=r.i32()
        flags=struct.unpack_from("<H",r.d,r.p)[0]; r.p+=2
        tb=None; to=None
        if flags & 0x0001: tb=r.idx(bindex)
        else: to=r.vec(3)
        inh=None
        if flags & (0x0100|0x0200):
            ip=r.idx(bindex); iw=r.f32(); inh=(ip,iw)
        fx=None
        if flags & 0x0400: fx=r.vec(3)
        ax=None
        if flags & 0x0800: ax=(r.vec(3),r.vec(3))
        ek=None
        if flags & 0x2000: ek=r.i32()
        ik=None
        if flags & 0x0020:
            tg=r.idx(bindex); lp=r.i32(); la=r.f32(); lc=r.i32(); links=[]
            for _ in range(lc):
                lb=r.idx(bindex); hl=r.u8(); lim=None
                if hl: lim=(r.vec(3),r.vec(3))
                links.append((lb,lim))
            ik={"target":tg,"loop":lp,"angle":la,"links":links}
        bones.append({"i":len(bones),"name":nm,"en":en,"pos":pos,"parent":parent,"layer":layer,"flags":flags,"tail_bone":tb,"tail_offset":to,"inherit":inh,"fixed":fx,"axis":ax,"ext":ek,"ik":ik})
    meta["bones"]=bones
    return {"meta":meta,"verts":verts,"pos_after_bones":r.p,"size":len(data)}
if __name__=="__main__":
    res=parse(sys.argv[1]); meta=res["meta"]
    print("size",res["size"],"pos_after_bones",res["pos_after_bones"])
    print("version",meta["version"],"globals",meta["globals"])
    print("name",meta["name_jp"])
    print("verts",meta["vcount"],"indices",meta["indices"])
    print("textures",meta["textures"])
    print("materials",len(meta["materials"]))
    for m in meta["materials"]: print("  mat",m[0],"|",m[1],"|",m[2])
    print("bones",len(meta["bones"]))
    for b in meta["bones"]:
        print("%3d %-26s pos=(%7.3f,%7.3f,%7.3f) par=%3d layer=%2d fl=%04X tb=%s inh=%s ik=%s"%(
            b["i"],b["name"],b["pos"][0],b["pos"][1],b["pos"][2],b["parent"],b["layer"],b["flags"],b["tail_bone"],b["inherit"],
            None if b["ik"] is None else (b["ik"]["target"],b["ik"]["loop"],b["ik"]["angle"],[(l[0],l[1] is not None) for l in b["ik"]["links"]])))
    if len(sys.argv)>2:
        open(sys.argv[2],"w",encoding="utf-8").write(json.dumps({"meta":meta},ensure_ascii=False))
        print("json ->",sys.argv[2])
