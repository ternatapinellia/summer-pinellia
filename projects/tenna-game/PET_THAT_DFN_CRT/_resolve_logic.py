# -*- coding: utf-8 -*-
import glob, json, zipfile, io, sys
sb3 = glob.glob(r"C:\Users\mlxxz\Downloads\PET_THAT_CRT_*\PET_THAT_CRT.sb3")[0]
z = zipfile.ZipFile(sb3); proj = json.loads(z.read("project.json").decode("utf-8"))
out = []
def w(s=""): out.append(s)
for target in proj["targets"]:
    if target["isStage"]: continue
    b = target["blocks"]
    VAR = {vid: v[0] for vid, v in (target.get("variables") or {}).items()}
    for t2 in proj["targets"]:
        for vid, v in (t2.get("variables") or {}).items(): VAR[vid] = v[0]
    COST = {c.get("name"): c.get("name") for c in target["costumes"]}
    PROTO = {bid: (bl.get("mutation") or {}).get("proccode") for bid, bl in b.items()
             if isinstance(bl, dict) and bl.get("opcode") == "procedures_prototype"}
    CALLTGT = {}
    for bid, bl in b.items():
        if isinstance(bl, dict) and bl.get("opcode") == "procedures_call":
            CALLTGT[bid] = (bl.get("mutation") or {}).get("proccode")
    def lit(v):
        if isinstance(v, list):
            if v[0] == 12: return "var(%s)" % VAR.get(v[1], v[1])
            if v[0] == 13: return "list(%s)" % (v[1],)
            return repr(v[1])
        return repr(v)
    def ex(bid):
        bl = b.get(bid)
        if not isinstance(bl, dict): return "?"
        op = bl.get("opcode"); ins = bl.get("inputs") or {}
        fl = {k: v[0] for k, v in (bl.get("fields") or {}).items()}
        def i(k):
            v = ins.get(k)
            if not v: return None
            kind = v[0]
            x = v[1]
            if kind == 1:
                return ex(x) if isinstance(x, str) else lit(x)
            if kind in (2, 3):
                if isinstance(x, str): return ex(x)
                return lit(x[1] if isinstance(x, list) and len(x) > 1 else x)
            return "?"
        if op == "operator_equals": return "(%s = %s)" % (i("OPERAND1"), i("OPERAND2"))
        if op == "operator_lt": return "(%s < %s)" % (i("OPERAND1"), i("OPERAND2"))
        if op == "operator_gt": return "(%s > %s)" % (i("OPERAND1"), i("OPERAND2"))
        if op == "operator_and": return "(%s AND %s)" % (i("OPERAND1"), i("OPERAND2"))
        if op == "operator_or": return "(%s OR %s)" % (i("OPERAND1"), i("OPERAND2"))
        if op == "operator_not": return "(NOT %s)" % (i("OPERAND"),)
        if op == "operator_add": return "(%s + %s)" % (i("NUM1"), i("NUM2"))
        if op == "sensing_touchingobject": return "touching[%s]" % (i("TOUCHINGOBJECTMENU"),)
        if op == "sensing_mousedown": return "mouseDown"
        if op == "sensing_timer": return "timer"
        if op == "sensing_resettimer": return "resetTimer"
        if op == "procedures_call": return "CALL %s" % (CALLTGT.get(bid),)
        if op == "looks_switchcostumeto": return fl.get("COSTUME", "?")
        if op == "sound_play": return "play %s" % (fl.get("SOUND_MENU", "?"),)
        if op == "control_wait": return "wait %s" % (i("DURATION"),)
        if op == "control_wait_until": return "waitUntil %s" % (i("CONDITION"),)
        if op == "data_setvariableto": return "%s := %s" % (fl.get("VARIABLE"), i("VALUE"))
        if op == "data_changevariableby": return "%s += %s" % (fl.get("VARIABLE"), i("VALUE"))
        if op == "event_whenflagclicked": return "WHEN FLAG"
        return op
    def menu_in(bid, key="TOUCHINGOBJECTMENU"):
        bl = b.get(bid) or {}
        v = (bl.get("inputs") or {}).get(key)
        if isinstance(v, list) and len(v) > 1 and isinstance(v[1], str):
            m = b.get(v[1]) or {}
            return (m.get("fields") or {}).get(key, ["?"])[0]
        if isinstance(v, list) and len(v) > 1 and isinstance(v[1], list):
            return v[1][1]
        return None
    def walk(bid, depth):
        n = 0
        while bid and n < 500:
            n += 1
            bl = b.get(bid)
            if not isinstance(bl, dict): break
            op = bl.get("opcode")
            if op == "sensing_touchingobject":
                nm = menu_in(bid)
                txt = "if touching[%s]" % nm
                if "SUBSTACK" in (bl.get("inputs") or {}):
                    w("  " * depth + txt)
                    walk(bl["inputs"]["SUBSTACK"][1], depth + 1)
                else:
                    w("  " * depth + txt)
                bid = bl.get("next"); continue
            if op in ("control_if", "control_if_else", "control_repeat_until", "control_forever",
                      "control_repeat", "control_wait_until"):
                head = {"control_if": "if", "control_if_else": "if/else",
                        "control_repeat_until": "repeatUntil", "control_forever": "forever",
                        "control_repeat": "repeat", "control_wait_until": "waitUntil"}[op]
                cond = i_or_menu(bl)
                w("  " * depth + "%s %s" % (head, cond))
                if "SUBSTACK" in (bl.get("inputs") or {}):
                    walk(bl["inputs"]["SUBSTACK"][1], depth + 1)
                if "SUBSTACK2" in (bl.get("inputs") or {}) and bl["inputs"]["SUBSTACK2"][1]:
                    w("  " * depth + "else")
                    walk(bl["inputs"]["SUBSTACK2"][1], depth + 1)
                bid = bl.get("next"); continue
            w("  " * depth + ex(bid))
            bid = bl.get("next")
    def i_or_menu(bl):
        ins = bl.get("inputs") or {}
        for key in ("CONDITION",):
            v = ins.get(key)
            if v and v[0] in (2, 3):
                x = v[1]
                if isinstance(x, str): return ex(x)
                return lit(x[1] if isinstance(x, list) and len(x) > 1 else x)
        return "?"
    w("#" * 90)
    w("### TARGET %s" % target["name"])
    for bid, bl in b.items():
        if not isinstance(bl, dict) or not bl.get("topLevel"): continue
        head = ex(bid)
        w("=" * 90)
        w("SCRIPT %s" % head)
        walk(bid, 1)
open(r"C:\Users\mlxxz\Downloads\_logic_resolved.txt", "w", encoding="utf-8").write("\n".join(out))
print("ok", len(out))
