# -*- coding: utf-8 -*-
import json, struct, io
d=json.load(open(r"D:\summer-pinellia\_pmxwork\model.json",encoding="utf-8"))
out=io.open(r"D:\summer-pinellia\_pmxwork\_mats.txt","w",encoding="utf-8")
out.write("texs (%d):\n"%len(d["texs"]))
for i,t in enumerate(d["texs"]): out.write("  %2d %s\n"%(i,t))
out.write("\nmats (%d): [name_jp, name_en, facecount, texidx]\n"%len(d["mats"]))
tot=0
for i,m in enumerate(d["mats"]):
    out.write("  %2d %-40s faces=%6d tris=%6d tex=%s | %s\n"%(i,str(m[0]),m[2],m[2]//3,m[3],(m[1] if len(m)>1 else "")))
    tot+=m[2]//3
out.write("total tris %d\n"%tot)
out.close()
print("ok")
