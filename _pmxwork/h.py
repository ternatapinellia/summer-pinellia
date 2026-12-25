import json,sys
path=sys.argv[1]
for line in open(path,encoding="utf-8",errors="replace"):
    try: o=json.loads(line)
    except: continue
    t=o.get("type")
    if t=="response_item":
        p=o.get("payload",{})
        if p.get("role")=="user":
            c=p.get("content",[])
            txt="".join(x.get("text","") for x in c if isinstance(x,dict))
            if txt.strip():
                print("=== USER ===")
                print(txt[:1500])
        elif p.get("role")=="assistant":
            c=p.get("content",[])
            txt="".join(x.get("text","") for x in c if isinstance(x,dict) and x.get("type") in ("output_text","text"))
            if txt.strip():
                print("--- assistant ---")
                print(txt[:900])
