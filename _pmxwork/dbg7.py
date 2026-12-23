import struct
P=r"C:\Users\mlxxz\Downloads\Ennaios_Stable (3)_by_MMDRuan_0847d3b62af080917de1a38525d2d2e3\Ennaios_Stable\Ennaios_Stable.pmx"
data=open(P,"rb").read()
p=4
ver=struct.unpack_from("<f",data,p)[0]; p+=4
gc=data[p]; p+=1
g=list(data[p:p+gc]); p+=gc
print("ver",ver,"gc",gc,"g",g)
def text(p):
    n=struct.unpack_from("<i",data,p)[0]; p+=4
    return data[p:p+n].decode("utf-16-le","replace"), p+n
for _ in range(3):
    s,p=text(p); print("s",repr(s[:30]),"p",p)
print("next bytes at p:",data[p:p+20].hex())
# interpret as what?
print("as int", struct.unpack_from("<i",data,p)[0])
