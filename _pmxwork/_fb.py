# -*- coding: utf-8 -*-
import json, io
d=json.load(open(r"D:\summer-pinellia\_pmxwork\model.json",encoding="utf-8"))
b=d["bones"]
o=io.open(r"D:\summer-pinellia\_pmxwork\_fullbones.txt","w",encoding="utf-8")
o.write("TOTAL %d\n"%len(b))
o.write("\n=== IK bones ===\n")
for x in b:
    if x.get("ik"):
        ik=x["ik"]
        o.write("%3d %-18s pos=(%.3f,%.3f,%.3f) par=%s target=%s loop=%s ang=%s\n"%(x["i"],x["name"],*x["pos"],x["parent"],ik.get("target"),ik.get("loop"),ik.get("angle")))
        for l in ik.get("links") or []:
            o.write("      link bone=%s limit=%s\n"%((l[0], l[1])))
o.write("\n=== inherit ===\n")
for x in b:
    if x.get("inh"):
        o.write("%3d %-18s inh=%s\n"%(x["i"],x["name"],x["inh"]))
o.write("\n=== all bones ===\n")
for x in b:
    o.write("%3d %-34s par=%-4s pos=(%7.3f,%7.3f,%7.3f) fl=%04X to=%s\n"%(x["i"],x["name"],str(x["parent"]),*x["pos"],x["flags"],x.get("to")))
o.close()
print("ok")
