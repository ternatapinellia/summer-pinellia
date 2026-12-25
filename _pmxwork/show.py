import json
d=json.load(open(r"D:\summer-pinellia\_pmxwork\model.json",encoding="utf-8"))
bones=d["bones"]
print("total bones",len(bones))
print("name_jp",d["meta"]["name_jp"])
print("mats",[m[0] for m in d["mats"]])
print()
for b in bones:
    ik=""
    if b["ik"]:
        ik=" IK(target=%s loop=%s ang=%.1f links=%s)"%(b["ik"]["target"],b["ik"]["loop"],b["ik"]["angle"],[l[0] for l in b["ik"]["links"]])
    inh=""
    if b["inh"]: inh=" inh=(%s,%.2f)"%b["inh"]
    print("%3d %-22s en=%-20s pos=(%7.3f,%7.3f,%7.3f) par=%3d lay=%d fl=%04X%s%s"%(
        b["i"],b["name"],b["en"],b["pos"][0],b["pos"][1],b["pos"][2],b["parent"],b["layer"],b["flags"],inh,ik))
