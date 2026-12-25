# -*- coding: utf-8 -*-
import json, io
d=json.load(open(r"D:\summer-pinellia\_pmxwork\model.json",encoding="utf-8"))
out=io.open(r"D:\summer-pinellia\_pmxwork\_mats.txt","w",encoding="utf-8")
out.write("texs (%d):\n"%len(d["texs"]))
for i,t in enumerate(d["texs"]): out.write("  %2d %r\n"%(i,t))
out.write("\nmats (%d):\n"%len(d["mats"]))
for i,m in enumerate(d["mats"]):
    out.write("  %2d %r\n"%(i,m))
out.close()
print("ok")
