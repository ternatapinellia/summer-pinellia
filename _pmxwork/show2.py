import json
d=json.load(open(r"D:\summer-pinellia\_pmxwork\model.json",encoding="utf-8"))
bones=d["bones"]
print("--- all 191 names ---")
for b in bones:
    print("%3d %-24s"%(b["i"],b["name"]), end="  ")
    if b["i"]%4==3: print()
print()
print("--- 左足 subtree ---")
kids={}
for b in bones: kids.setdefault(b["parent"],[]).append(b["i"])
def sub(i,dep=0):
    b=bones[i]
    print("  "*dep+"%3d %-22s pos=(%.2f,%.2f,%.2f)"%(i,b["name"],*b["pos"]))
    for c in kids.get(i,[]): sub(c,dep+1)
sub(8)
print("--- 左足 IK chain ---")
for b in bones:
    if b["ik"]:
        print("IK",b["i"],b["name"],"target",b["ik"]["target"],"links",[(l[0],bones[l[0]]["name"],l[1]) for l in b["ik"]["links"]],"loop",b["ik"]["loop"],"ang",b["ik"]["angle"])
print("--- 左足 related inherit/flag ---")
for i in [8,9,10,11,12,13,14,15,16,17,18,19,183,184,185,186,187,188]:
    b=bones[i]
    print(i,b["name"],"fl=%04X"%b["flags"],"tb",b["tb"],"to",None if b["to"] is None else [round(x,4) for x in b["to"]],"inh",b["inh"],"layer",b["layer"])
