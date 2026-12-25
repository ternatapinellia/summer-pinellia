import json
d=json.load(open(r"D:\summer-pinellia\_pmxwork\model.json",encoding="utf-8"))
bones=d["bones"]
for b in bones:
    if any(k in b["name"] for k in ("足","ひざ","Knee","Thigh","Pelvis","下半身","腰")):
        print("%3d %-16s pos=(%8.4f,%8.4f,%8.4f) par=%3d fl=%04X tailb=%s to=%s"%(b["i"],b["name"],b["pos"][0],b["pos"][1],b["pos"][2],b["parent"],b["flags"],b["tb"],b["to"]))
