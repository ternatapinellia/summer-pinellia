import struct
P=r"C:\Users\mlxxz\Downloads\Ennaios_Stable (3)_by_MMDRuan_0847d3b62af080917de1a38525d2d2e3\Ennaios_Stable\Ennaios_Stable.pmx"
data=open(P,"rb").read()
p=4
ver=struct.unpack_from("<f",data,p)[0]; p+=4
gc=data[p]; p+=1
g=list(data[p:p+gc]); p+=gc
enc="utf-16-le" if g[0]==0 else "utf-8"
add_uv=g[1]; vsize=g[2]
def text(p):
    n=struct.unpack_from("<i",data,p)[0]; p+=4
    return data[p:p+n].decode(enc,"replace"), p+n
for _ in range(4):
    s,p=text(p)
vc=struct.unpack_from("<i",data,p)[0]; p+=4
print("vcount",vc,"start",p,"add_uv",add_uv,"vsize",vsize)
bad=0
dtcount={}
for i in range(vc):
    start=p
    q=p+12+12+8+add_uv*16
    dt=data[q]; q+=1
    dtcount[dt]=dtcount.get(dt,0)+1
    if dt==0: q+=vsize
    elif dt==1: q+=2*vsize+4
    elif dt==2: q+=4*vsize+16
    elif dt==3: q+=2*vsize+8+36
    elif dt==4: q+=4*vsize+16
    else:
        bad+=1
        if bad<=5:
            print("BAD dt",dt,"at",q-1,"vertex",i)
        # try to recover: assume single bone
        q+=vsize
    p=q
print("after verts p",p,"expected next i32 (faces) =",struct.unpack_from("<i",data,p)[0],"dtcount",dtcount,"bad",bad)
