import json
d=json.load(open(r"D:\summer-pinellia\_pmxwork\model.json",encoding="utf-8"))
bones=d["bones"]
kw=["足","ひざ","膝","腰","下半身","上半身","センター","つま先","足首","Thigh","Leg","Pelvis","Hip","Knee","Ankle","Toe","Spine","Dress","髪"]
for i,b in enumerate(bones):
    n=b["name"]
    if any(k in n for k in kw):
        p=b["pos"]; t=b.get("tb") or b.get("to") or (0,0,0)
        print("%3d %-34s parent=%-4s pos=(%7.3f,%7.3f,%7.3f) tailoff=(%7.3f,%7.3f,%7.3f) flags=%s layer=%s"%(i,n,str(b.get("parent")),p[0],p[1],p[2],t[0],t[1],t[2],b.get("flags"),b.get("layer")))
