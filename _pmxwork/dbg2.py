import struct
data=open(r"C:\Users\mlxxz\Downloads\Ennaios_Stable (3)_by_MMDRuan_0847d3b62af080917de1a38525d2d2e3\Ennaios_Stable\Ennaios_Stable.pmx","rb").read()
p=4
ver=struct.unpack_from("<f",data,p)[0]; p+=4
gc=data[p]; p+=1
g=list(data[p:p+gc]); p+=gc
enc="utf-16-le" if g[0]==0 else "utf-8"
print("globals",g)
def text(p):
    n=struct.unpack_from("<i",data,p)[0]; p+=4
    return data[p:p+n].decode(enc,"replace"), p+n
for _ in range(4):
    s,p=text(p)
vc=struct.unpack_from("<i",data,p)[0]; p+=4
add_uv=g[1]; vsize=g[2]
for i in range(6):
    q=p
    pos=struct.unpack_from("<3f",data,q)
    q+=12+12+8+add_uv*16
    dt=data[q]; q+=1
    if dt==0:
        b=struct.unpack_from("<H",data,q)[0]; q+=vsize
    elif dt==1:
        b=struct.unpack_from("<HH",data,q); q+=2*vsize
        w=struct.unpack_from("<f",data,q)[0]; q+=4
    elif dt==2:
        b=struct.unpack_from("<HHHH",data,q); q+=4*vsize
        w=struct.unpack_from("<4f",data,q); q+=16
    elif dt==3:
        b=struct.unpack_from("<HH",data,q); q+=2*vsize
        w=struct.unpack_from("<2f",data,q); q+=8+36
    elif dt==4:
        b=struct.unpack_from("<HHHH",data,q); q+=4*vsize
        w=struct.unpack_from("<4f",data,q); q+=16
    else:
        print("BAD dt",dt,"at",q-1,"iter",i); break
    print(i,"start",p,"pos",["%.3f"%x for x in pos],"dt",dt,"b",b,"end",q)
    p=q
print("after 6 p",p)
