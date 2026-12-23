import struct
P=r"C:\Users\mlxxz\Downloads\Ennaios_Stable (3)_by_MMDRuan_0847d3b62af080917de1a38525d2d2e3\Ennaios_Stable\Ennaios_Stable.pmx"
data=open(P,"rb").read()
start=173
p=start
for i in range(12):
    q=p+12+12+8+2*16
    dt=data[q]
    pos=struct.unpack_from("<3f",data,p)
    nxt=q+1
    desc=""
    if dt==0:
        b=struct.unpack_from("<H",data,q+1)[0]; desc="dt0 bone=%d"%b; nxt=q+1+2
    elif dt==1:
        b0,b1=struct.unpack_from("<HH",data,q+1); w=struct.unpack_from("<f",data,q+1+4)[0]; desc="dt1 b=%d,%d w=%.3f"%(b0,b1,w); nxt=q+1+4+4
    elif dt==2:
        b=struct.unpack_from("<4H",data,q+1); w=struct.unpack_from("<4f",data,q+1+8); desc="dt2 b=%s w=%s"%(b,["%.2f"%x for x in w]); nxt=q+1+8+16
    elif dt==3:
        b=struct.unpack_from("<HH",data,q+1); desc="dt3 b=%s"%str(b); nxt=q+1+4+8+36
    elif dt==4:
        b=struct.unpack_from("<4H",data,q+1); desc="dt4 b=%s"%str(b); nxt=q+1+8+16
    else:
        desc="BAD dt=%d"%dt; nxt=q+1+2
    print("v%-2d @%-6d pos=%s dt@%d=%d %s next=%d"%(i,p,["%.3f"%x for x in pos],q,dt,desc,nxt))
    p=nxt
