import struct
P=r"C:\Users\mlxxz\Downloads\Ennaios_Stable (3)_by_MMDRuan_0847d3b62af080917de1a38525d2d2e3\Ennaios_Stable\Ennaios_Stable.pmx"
data=open(P,"rb").read()
for a in range(760,800,16):
    print(a, " ".join("%02x"%x for x in data[a:a+16]))
print()
# print as floats from 760
for k in range(8):
    q=760+4*k
    print(q, "%.6f"%struct.unpack_from("<f",data,q)[0])
