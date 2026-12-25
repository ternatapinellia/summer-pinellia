import struct, sys
P=r"C:\Users\mlxxz\Downloads\Ennaios_Stable (3)_by_MMDRuan_0847d3b62af080917de1a38525d2d2e3\Ennaios_Stable\Ennaios_Stable.pmx"
data=open(P,"rb").read()
def rd(p): return struct.unpack_from("<i",data,p)[0]
def rf(p): return struct.unpack_from("<f",data,p)[0]
def rt(p,enc):
    n=rd(p); return data[p+4:p+4+n].decode(enc,"replace"), p+4+n
p=4
ver=rf(p); p+=4
gc=data[p]; p+=1
g=list(data[p:p+gc]); p+=gc
enc="utf-16-le" if g[0]==0 else "utf-8"
vsize,txsize,msize,bsize,mosize,rsize=g[2:8]
def gidx(p,size,signed=True):
    if size==1:
        v=data[p]; return (-1 if (signed and v==0xFF) else v),p+1
    if size==2:
        v=struct.unpack_from("<H",data,p)[0]; return (-1 if (signed and v==0xFFFF) else v),p+2
    return struct.unpack_from("<i",data,p)[0],p+4
for _ in range(4): s,p=rt(p,enc)
vc=rd(p); p+=4
p=173
for i in range(vc):
    p+=12+12+8+g[1]*16
    dt=data[p]; p+=1
    if dt==0: p+=vsize
    elif dt==1: p+=2*vsize+4
    elif dt==2: p+=4*vsize+16
    elif dt==3: p+=2*vsize+8+36
    elif dt==4: p+=4*vsize+16
    p+=4
sc=rd(p); p+=4+sc*vsize
tc=rd(p); p+=4
for _ in range(tc): s,p=rt(p,enc)
mc=rd(p); p+=4
for _ in range(mc):
    nj,p=rt(p,enc); ne,p=rt(p,enc); p+=16+12+4+12+1+16+4+txsize*2+1
    tf=data[p]; p+=1
    p+= txsize if tf==0 else 1
    mm,p=rt(p,enc); fc=rd(p); p+=4
bc=rd(p); p+=4
bone_names=[]
for _ in range(bc):
    nj,p=rt(p,enc); ne,p=rt(p,enc); bone_names.append(nj)
    p+=12
    _,p=gidx(p,bsize); p+=4
    flags=struct.unpack_from("<H",data,p)[0]; p+=2
    if flags&1: _,p=gidx(p,bsize)
    else: p+=12
    if flags&(0x100|0x200): _,p=gidx(p,bsize); p+=4
    if flags&0x400: p+=12
    if flags&0x800: p+=24
    if flags&0x2000: p+=4
    if flags&0x20:
        _,p=gidx(p,bsize); p+=4+4; lc=rd(p); p+=4
        for _ in range(lc):
            _,p=gidx(p,bsize); hl=data[p]; p+=1
            if hl: p+=24
print("after bones p",p,"expect 3869428")
# morphs
moc=rd(p); p+=4
print("morph count",moc)
for _ in range(moc):
    nm,p=rt(p,enc); ne,p=rt(p,enc)
    panel=data[p]; p+=1
    mt=data[p]; p+=1
    oc=rd(p); p+=4
    if mt==0:
        p+=oc*16
    elif mt==1:
        p+=(4+4*mosize)*oc
    elif mt==2:
        p+=4*oc
    elif mt in (3,4,5,6,7):
        p+=oc*16
    elif mt==8:
        p+=oc*(4+4+16+16)
    elif mt==9:
        p+=oc*(4+16+16+16+4+4+16)
    elif mt==10:
        p+=oc*(4+4+16+16+16+4+4+16)
print("after morphs p",p)
dc=rd(p); p+=4
print("display frames",dc)
for _ in range(dc):
    nm,p=rt(p,enc); ne,p=rt(p,enc); sp=data[p]; p+=1
    n=rd(p); p+=4+rcount if False else p
    n=struct.unpack_from("<i",data,p)[0]; p+=4
    for _ in range(n):
        p+=1
        _,p=gidx(p,bsize if False else bsize)
        # index may be morph -> but use bone size for now
print("after display p",p)
rbc=rd(p); p+=4
print("rigid bodies",rbc)
for _ in range(rbc):
    nm,p=rt(p,enc); ne,p=rt(p,enc)
    _,p=gidx(p,bsize)
    grp=data[p]; p+=1
    nomask=struct.unpack_from("<H",data,p)[0]; p+=2
    shape=data[p]; p+=1
    p+=12*3+12*3+12*3
    print("   RB %-28s bone=%s shape=%d"%(nm,_ if False else "",shape))
    break
