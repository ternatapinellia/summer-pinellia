import struct
P=r"C:\Users\mlxxz\Downloads\Ennaios_Stable (3)_by_MMDRuan_0847d3b62af080917de1a38525d2d2e3\Ennaios_Stable\Ennaios_Stable.pmx"
data=open(P,"rb").read()
p=4
ver=struct.unpack_from("<f",data,p)[0]; p+=4
gc=data[p]; p+=1
g=list(data[p:p+gc]); p+=gc
print("gc",gc,"g",g)
p=p+4
def text(p):
    n=struct.unpack_from("<i",data,p)[0]; p+=4
    return data[p:p+n].decode("utf-16-le","replace"), p+n
for _ in range(3):
    s,p=text(p)
vc=struct.unpack_from("<i",data,p)[0]; p+=4
print("vc",vc,"p",p)
add_uv=g[1]; vsize=g[2]
def show(q):
    return " ".join("%02x"%x for x in data[q:q+70])
for i in range(12):
    print("v%d @%d dump:"%(i,p), show(p))
    pos=struct.unpack_from("<3f",data,p)
    q=p+12+12+8+add_uv*16
    dt=data[q]
    print("   pos",pos,"dt@",q,"=",dt)
    if dt==0: q+=1+vsize
    elif dt==1: q+=1+2*vsize+4
    elif dt==2: q+=1+4*vsize+16
    elif dt==3: q+=1+2*vsize+8+36
    elif dt==4: q+=1+4*vsize+16
    else:
        print("BAD"); break
    print("   next",q)
    p=q
