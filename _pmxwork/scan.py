import struct
P=r"C:\Users\mlxxz\Downloads\Ennaios_Stable (3)_by_MMDRuan_0847d3b62af080917de1a38525d2d2e3\Ennaios_Stable\Ennaios_Stable.pmx"
data=open(P,"rb").read()
targets="全ての親 センター 上半身 左足 右足 左足ＩＫ 右足ＩＫ 左腕 右腕 頭 首 下半身"
for t in targets.split():
    tb=t.encode("utf-16-le")
    idx=data.find(tb)
    print(t, "at", idx)
