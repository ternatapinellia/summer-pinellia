# -*- coding: utf-8 -*-
import json, io
P=r"C:\Users\mlxxz\.codex\sessions\2026\12\23\rollout-2026-12-23T11-25-12-01a2a0ee-7878-7bd3-8528-ff9708c72ea0.jsonl"
out=io.open(r"D:\summer-pinellia\_pmxwork\_asst_full.txt","w",encoding="utf-8")
for line in io.open(P,encoding="utf-8"):
    try: o=json.loads(line)
    except: continue
    pl=o.get("payload") or {}
    if o.get("type")=="response_item" and pl.get("type")=="message" and pl.get("role")=="assistant":
        for c in pl.get("content") or []:
            if c.get("type")=="output_text":
                out.write("=== ORD %s ===\n%s\n\n"%(o.get("ordinal"),c.get("text","")))
out.close()
print("ok")
