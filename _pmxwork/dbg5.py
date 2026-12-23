import struct
P=r"C:\Users\mlxxz\Downloads\Ennaios_Stable (3)_by_MMDRuan_0847d3b62af080917de1a38525d2d2e3\Ennaios_Stable\Ennaios_Stable.pmx"
data=open(P,"rb").read()
p0=4
ver=struct.unpack_from("<f",data,p0)[0]; p0+=4
gc=data[p0]; p0+=1
g=list(data[p0:p0+gc]); p0+=gc
enc="utf-16-le" if g[0]==0 else "utf-8"
def text(p):
    n=struct.unpack_from("<i",data,p)[0]; p+=4
    return data[p:p+n].decode(enc,"replace"), p+n
for _ in range(4):
    s,p=text(p0) if False else (None,p0)
    0
# redo cleanly
p=p0
for _ in range(4):
    s,p=text(p)
vc=struct.unpack_from("<i",data,p)[0]; p+=4
vsize=g[2]
print("vc",vc,"vsize",vsize,"globals",g)
for auv in range(0,5):
    pp=p; bad=0; ok=0
    for i in range(vc):
        q=pp+12+12+8+auv*16
        dt=data[q]; q+=1
        if dt==0: q+=vsize
        elif dt==1: q+=2*vsize+4
        elif dt==2: q+=4*vsize+16
        elif dt==3: q+=2*vsize+8+36
        elif dt==4: q+=4*vsize+16
        else: bad+=1; break
        pp=q
    endv=struct.unpack_from("<i",data,pp)[0]
    print("auv",auv,"stopped at vert",i,"bad",bad,"next i32",endv,"pp",pp)
