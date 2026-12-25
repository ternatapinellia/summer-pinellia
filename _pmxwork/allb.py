import json
d=json.load(open(r"D:\summer-pinellia\_pmxwork\model.json",encoding="utf-8"))
bones=d["bones"]
for i,b in enumerate(bones):
    print("%3d %-36s p=%-4s Y=%7.3f X=%7.3f"%(i,b["name"],str(b.get("parent")),b["pos"][1],b["pos"][0]))
