import struct
P=r"C:\Users\mlxxz\Downloads\Ennaios_Stable (3)_by_MMDRuan_0847d3b62af080917de1a38525d2d2e3\Ennaios_Stable\Ennaios_Stable.pmx"
data=open(P,"rb").read()
start=173
for i in range(0,4):
    q=start  # we will manually compute below
print("bytes 173..300:")
for a in range(173,300,16):
    chunk=data[a:a+16]
    print(a, " ".join("%02x"%x for x in chunk))
print()
print("as floats from 173:")
for k in range(0,20):
    q=173+4*k
    print(k, q, "%.5f"%struct.unpack_from("<f",data,q)[0])
