# -*- coding: utf-8 -*-
import json, io
d=json.load(open(r"D:\summer-pinellia\_pmxwork\model.json",encoding="utf-8"))
b=d["bones"]
f=io.open(r"D:\summer-pinellia\_pmxwork\_bones.txt","w",encoding="utf-8")
f.write("idx name parent  posX posY posZ  toX toY toZ  layer\n")
for i,x in enumerate(b):
    p=x["pos"]; t=x.get("to") or (0,0,0)
    f.write("%3d %-38s p=%-4s  X%7.3f Y%7.3f Z%7.3f   to(%6.3f,%6.3f,%6.3f) L%s\n"%(i,x["name"],str(x.get("parent")),p[0],p[1],p[2],t[0],t[1],t[2],x.get("layer")))
f.close()
print("ok")
