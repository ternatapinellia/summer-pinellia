import struct
data=open(r"C:\Users\mlxxz\Downloads\Ennaios_Stable (3)_by_MMDRuan_0847d3b62af080917de1a38525d2d2e3\Ennaios_Stable\Ennaios_Stable.pmx","rb").read()
p=4
ver=struct.unpack_from("<f",data,p)[0]; p+=4
gc=data[p]; p+=1
g=list(data[p:p+gc]); p+=gc
print("ver",ver,"gc",gc,"globals",g)
enc="utf-16-le" if g[0]==0 else "utf-8"
def text(p):
    n=struct.unpack_from("<i",data,p)[0]; p+=4
    return data[p:p+n].decode(enc,"replace"), p+n
for _ in range(4):
    s,p=text(p); print("str",repr(s[:40]),"p",p)
vc=struct.unpack_from("<i",data,p)[0]; p+=4
print("vcount",vc,"data start",p)
per=12+12+8+g[1]*16
print("per vertex bytes before deform",per)
for i in range(3):
    q=p+i*per
    pos=struct.unpack_from("<3f",data,q)
    nrm=struct.unpack_from("<3f",data,q+12)
    uv=struct.unpack_from("<2f",data,q+24)
    dt=data[q+per]
    print(i,"q",q,"pos",pos,"nrm",nrm,"uv",uv,"dt",dt,"next",data[q+per+1:q+per+17].hex())
