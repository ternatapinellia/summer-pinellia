# -*- coding: utf-8 -*-
import json, io
P=r"C:\Users\mlxxz\.codex\sessions\2026\12\23\rollout-2026-12-23T11-25-12-01a2a0ee-7878-7bd3-8528-ff9708c72ea0.jsonl"
for line in io.open(P,encoding="utf-8"):
    try: o=json.loads(line)
    except: continue
    pl=o.get("payload") or {}
    if o.get("type")=="response_item" and pl.get("type")=="message" and pl.get("role")=="user":
        for c in pl.get("content") or []:
            if c.get("type")=="input_text":
                print("=== ORD",o.get("ordinal"),"===")
                print(c.get("text")[:1500])
