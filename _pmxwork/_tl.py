# -*- coding: utf-8 -*-
import json, io
P=r"C:\Users\mlxxz\.codex\sessions\2026\12\23\rollout-2026-12-23T11-25-12-01a2a0ee-7878-7bd3-8528-ff9708c72ea0.jsonl"
out=io.open(r"D:\summer-pinellia\_pmxwork\_timeline.txt","w",encoding="utf-8")
for line in io.open(P,encoding="utf-8"):
    line=line.strip()
    if not line: continue
    try: o=json.loads(line)
    except: continue
    t=o.get("type"); pl=o.get("payload") or {}
    pt=pl.get("type")
    if t=="response_item":
        if pt=="message":
            role=pl.get("role")
            kinds=[]
            for c in (pl.get("content") or []):
                k=c.get("type")
                if k=="input_text":
                    kinds.append("text(%d)"%len(c.get("text","")))
                elif k in ("output_text","Text"):
                    kinds.append("out(%d)"%len(c.get("text","")))
                else:
                    kinds.append(k)
            txt="",
            for c in (pl.get("content") or []):
                if c.get("type")=="input_text": txt=c.get("text","")[:200]
                elif c.get("type") in("output_text","Text"): txt=c.get("text","")[:160]
            out.write("[%s] MSG %s %s :: %s\n"%(o.get("ordinal"),role,"|".join(kinds),txt.replace("\n"," ")))
        elif pt=="function_call":
            a=pl.get("arguments") or ""
            out.write("[%s] CALL %s :: %s\n"%(o.get("ordinal"),pl.get("name"),a[:180].replace("\\n"," ")))
        elif pt=="function_call_output":
            o2=pl.get("output")
            if isinstance(o2,list):
                kinds=[i.get("type") for i in o2 if isinstance(i,dict)]
                out.write("[%s] OUT [%s]\n"%(o.get("ordinal"),",".join(kinds)))
            else:
                s=str(o2)
                out.write("[%s] OUT :: %s\n"%(o.get("ordinal"),s[:200].replace("\n"," ")))
    elif t=="event_msg":
        if pt=="item_completed":
            it=pl.get("item") or {}
            if it.get("type") in("AgentMessage","Reasoning"):
                txt=""
                for c in (it.get("content") or []):
                    if c.get("type")=="Text": txt=c.get("text","")
                out.write("[%s] %s :: %s\n"%(o.get("ordinal"),it.get("type"),txt[:300].replace("\n"," ")))
out.close()
print("done")
