# -*- coding: utf-8 -*-
"""PET THAT CRT: pat to drowsy, let go -> fall asleep.

Original logic (head: HeadPat/h_sleep_time, bellay: bellay/b_sleep_timer):

  counter script (forever):
      if <flag> == 1:
          repeat until (<flag> == 0 or <timer> == 30): wait 1 ; <timer> += 1
      if (<flag> == 0 and <timer> < 30): <timer> := 0     <- wipes progress

  main loop:
      if not (<h_sleep_time> == 30 or <b_sleep_timer> == 30): idle/excite/sad
      else:                                                   sleep

So the only way to sleep was to hold for a full 30s. Releasing while already
drowsy (timer >= 15) reset the counter and it went back to the idle loop.

Patch:
  1. keep the counter once drowsy  (< 30  ->  < 15)  in the reset guard only
  2. sleep branch also fires when drowsy (>= 15) and released

Pat to drowsy, let go -> asleep.  Hold to 30 -> asleep.  Short tap -> idle.
"""
import base64, io, json, os, random, re, shutil, sys, zipfile

sys.stdout.reconfigure(encoding="utf-8")

HERE = os.path.dirname(os.path.abspath(__file__))
SB3 = os.path.join(HERE, "PET_THAT_CRT.sb3")
HTML = os.path.join(HERE, "PET_THAT_CRT.html")
SB3_BAK = os.path.join(HERE, "PET_THAT_CRT.before-sleep-fix.sb3")
HTML_BAK = os.path.join(HERE, "PET_THAT_CRT.before-sleep-fix.html")

DROWSY, DEEP = 15, 30
ALPHABET = ("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
            "!#$%()*+,-./:;=?@[]^_`{|}~")


def uniq(used):
    while True:
        bid = "".join(random.choice(ALPHABET) for _ in range(20))
        if bid not in used:
            return bid


def literal(value):
    if isinstance(value, list) and len(value) > 1:
        inner = value[1]
        if isinstance(inner, list) and len(inner) > 1:
            return str(inner[1])
    return None


def quoted_var(blocks, value):
    """Variable name if the slot is a variable reporter, else None."""
    if isinstance(value, list) and len(value) > 1:
        inner = value[1]
        if isinstance(inner, str):
            blk = blocks.get(inner)
            if isinstance(blk, dict):
                if blk.get("opcode") == "data_variable":
                    return (blk.get("fields") or {}).get("VARIABLE", [None])[0]
            return None
        if isinstance(inner, list) and inner and inner[0] == 12:
            return inner[1]
    return None


def block_id(value):
    if isinstance(value, list) and len(value) > 1 and isinstance(value[1], str):
        return value[1]
    return None


def patch_project(project, log):
    tenna = [t for t in project["targets"] if t.get("name") == "tenna"]
    if not tenna:
        raise SystemExit("no tenna target")
    blocks = tenna[0]["blocks"]

    vid = {}
    for target in project["targets"]:
        for ident, payload in (target.get("variables") or {}).items():
            vid[payload[0]] = ident
    for name in ("h_sleep_time", "b_sleep_timer", "HeadPat", "bellay"):
        if name not in vid:
            raise SystemExit("missing variable %s" % name)

    def new_block(opcode, parent, inputs=None):
        bid = uniq(blocks)
        blocks[bid] = {"opcode": opcode, "next": None, "parent": parent,
                       "inputs": inputs or {}, "fields": {},
                       "shadow": False, "topLevel": False}
        return bid

    # -- 1. reset guard: <timer> < 30  ->  <timer> < 15 ---------------------
    for timer, flag in (("h_sleep_time", "HeadPat"), ("b_sleep_timer", "bellay")):
        hits = []
        for bid, blk in blocks.items():
            if not isinstance(blk, dict) or blk.get("opcode") != "operator_lt":
                continue
            ins = blk.get("inputs") or {}
            if quoted_var(blocks, ins.get("OPERAND1")) != timer:
                continue
            if literal(ins.get("OPERAND2")) != str(DEEP):
                continue
            and_blk = blocks.get(blk.get("parent"))
            if not isinstance(and_blk, dict) or and_blk.get("opcode") != "operator_and":
                continue
            # the other operand of the AND must be <flag> == 0
            a_ins = and_blk.get("inputs") or {}
            others = [a_ins.get("OPERAND1"), a_ins.get("OPERAND2")]
            ok = False
            for slot in others:
                sub = blocks.get(block_id(slot))
                if isinstance(sub, dict) and sub.get("opcode") == "operator_equals":
                    s_ins = sub.get("inputs") or {}
                    if quoted_var(blocks, s_ins.get("OPERAND1")) == flag and \
                            literal(s_ins.get("OPERAND2")) == "0":
                        ok = True
            if not ok:
                continue
            hits.append(bid)
        if len(hits) != 1:
            raise SystemExit("reset guard for %s: found %d (expect 1)" % (timer, len(hits)))
        blocks[hits[0]]["inputs"]["OPERAND2"] = [1, [10, str(DROWSY)]]
        log("keep-counter  %s < 30 -> < 15   [%s]" % (timer, hits[0]))

    # -- 2. find the deep-sleep OR (both timers == 30) --------------------
    deep_id = None
    for bid, blk in blocks.items():
        if not isinstance(blk, dict) or blk.get("opcode") != "operator_or":
            continue
        ins = blk.get("inputs") or {}
        names, lits = [], []
        for key in ("OPERAND1", "OPERAND2"):
            sub = blocks.get(block_id(ins.get(key)))
            if not isinstance(sub, dict) or sub.get("opcode") != "operator_equals":
                names = []
                break
            s_ins = sub.get("inputs") or {}
            names.append(quoted_var(blocks, s_ins.get("OPERAND1")))
            lits.append(literal(s_ins.get("OPERAND2")))
        if names and set(lits) == {str(DEEP)} and \
                set(names) == {"h_sleep_time", "b_sleep_timer"}:
            if deep_id is not None:
                raise SystemExit("more than one deep-sleep OR")
            deep_id = bid
    if deep_id is None:
        raise SystemExit("deep-sleep OR not found")

    nots = [b for b, blk in blocks.items()
            if isinstance(blk, dict) and blk.get("opcode") == "operator_not"
            and block_id((blk.get("inputs") or {}).get("OPERAND")) == deep_id]
    if len(nots) != 1:
        raise SystemExit("operator_not wrapping the deep OR: found %d" % len(nots))
    not_id = nots[0]

    top_or = new_block("operator_or", not_id)
    drowsy_or = new_block("operator_or", top_or)
    blocks[top_or]["inputs"] = {"OPERAND1": [2, deep_id], "OPERAND2": [2, drowsy_or]}
    blocks[deep_id]["parent"] = top_or
    blocks[not_id]["inputs"]["OPERAND"] = [2, top_or]

    def released_while_drowsy(timer, flag):
        lt = new_block("operator_lt", None,
                       {"OPERAND1": [3, [12, timer, vid[timer]], [10, ""]],
                        "OPERAND2": [1, [10, str(DROWSY)]]})
        nott = new_block("operator_not", None, {"OPERAND": [2, lt]})
        blocks[lt]["parent"] = nott
        eq = new_block("operator_equals", None,
                       {"OPERAND1": [3, [12, flag, vid[flag]], [10, ""]],
                        "OPERAND2": [1, [10, "0"]]})
        and_id = new_block("operator_and", drowsy_or,
                           {"OPERAND1": [2, nott], "OPERAND2": [2, eq]})
        blocks[nott]["parent"] = and_id
        blocks[eq]["parent"] = and_id
        return and_id

    head = released_while_drowsy("h_sleep_time", "HeadPat")
    belly = released_while_drowsy("b_sleep_timer", "bellay")
    blocks[drowsy_or]["inputs"] = {"OPERAND1": [2, head], "OPERAND2": [2, belly]}
    log("sleep branch  not(deep) -> not(deep or drowsy-and-released)")
    log("  head clause   [%s]" % head)
    log("  bellay clause [%s]" % belly)
    return blocks


def read_sb3(path):
    with zipfile.ZipFile(path) as zf:
        order = [n for n in zf.namelist() if n != "project.json"]
        project = json.loads(zf.read("project.json").decode("utf-8"))
        assets = {n: zf.read(n) for n in order}
    return project, assets, order


def write_sb3(path, project, assets, order):
    tmp = path + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        zf.writestr("project.json",
                    json.dumps(project, ensure_ascii=False, separators=(",", ":")))
        for name in order:
            zf.writestr(name, assets[name])
    os.replace(tmp, path)


def main():
    for path in (SB3, HTML):
        if not os.path.isfile(path):
            raise SystemExit("not found: %s" % path)
    if not os.path.isfile(SB3_BAK):
        shutil.copy2(SB3, SB3_BAK)
        print("backup -> %s" % os.path.basename(SB3_BAK))

    # --- sb3 ---
    project, assets, order = read_sb3(SB3)
    patch_project(project, print)
    write_sb3(SB3, project, assets, order)
    print("sb3 written  %.2f MB" % (os.path.getsize(SB3) / 1048576.0))

    # --- html (embedded project.json only; assets untouched) ---
    html = io.open(HTML, "r", encoding="utf-8").read()
    pat = re.compile(r'(<script id="project-data" type="text/plain">)'
                     r'([A-Za-z0-9+/=\s]+)(</script>)')
    m = list(pat.finditer(html))
    if len(m) != 1:
        raise SystemExit("project-data occurrences: %d" % len(m))
    m = m[0]
    raw = base64.b64decode(re.sub(r"\s+", "", m.group(2)))
    with zipfile.ZipFile(io.BytesIO(raw)) as zf:
        order2 = [n for n in zf.namelist() if n != "project.json"]
        proj2 = json.loads(zf.read("project.json").decode("utf-8"))
        assets2 = {n: zf.read(n) for n in order2}
    if not os.path.isfile(HTML_BAK):
        shutil.copy2(HTML, HTML_BAK)
        print("backup -> %s" % os.path.basename(HTML_BAK))
    patch_project(proj2, lambda s: None)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        zf.writestr("project.json",
                    json.dumps(proj2, ensure_ascii=False, separators=(",", ":")))
        for name in order2:
            zf.writestr(name, assets2[name])
    payload = base64.b64encode(buf.getvalue()).decode("ascii")
    html = html[:m.start(2)] + payload + html[m.end(2):]
    tmp = HTML + ".tmp"
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(html)
    os.replace(tmp, HTML)
    print("html written %.2f MB (assets/audio untouched)" % (os.path.getsize(HTML) / 1048576.0))

    # --- verify: read the main loop condition back ---
    proj3, _, _ = read_sb3(SB3)
    blocks = [t for t in proj3["targets"] if t["name"] == "tenna"][0]["blocks"]

    def render(bid, depth=0):
        blk = blocks.get(bid)
        if not isinstance(blk, dict):
            return "<%s>" % bid
        op = blk.get("opcode")
        ins = blk.get("inputs") or {}
        if depth > 8:
            return op
        if op in ("operator_and", "operator_or"):
            return "(%s %s %s)" % (render(block_id(ins.get("OPERAND1")), depth + 1),
                                   op.split("_")[1].upper(),
                                   render(block_id(ins.get("OPERAND2")), depth + 1))
        if op == "operator_not":
            return "NOT %s" % render(block_id(ins.get("OPERAND")), depth + 1)
        if op in ("operator_equals", "operator_lt", "operator_gt"):
            left = blk.get("inputs", {}).get("OPERAND1")
            name = None
            if isinstance(left, list) and len(left) > 1:
                inner = left[1]
                if isinstance(inner, list) and len(inner) > 1:
                    name = inner[1]
                elif isinstance(inner, str):
                    name = (blocks.get(inner, {}).get("fields") or {}).get("VARIABLE", [None])[0]
            sym = {"operator_equals": "=", "operator_lt": "<", "operator_gt": ">"}[op]
            return "(%s %s %s)" % (name, sym, literal(ins.get("OPERAND2")))
        return op

    cond = None
    for bid, blk in blocks.items():
        if not isinstance(blk, dict) or blk.get("opcode") != "control_if_else":
            continue
        parent = blocks.get(blk.get("parent"))
        if not isinstance(parent, dict) or parent.get("opcode") != "control_forever":
            continue
        candidate = block_id((blk.get("inputs") or {}).get("CONDITION"))
        text = render(candidate)
        if "h_sleep_time" in text and "b_sleep_timer" in text:
            cond = text
    print("main condition: %s" % cond)
    if cond is None or "None" in cond or "<" not in cond:
        raise SystemExit("VERIFY FAILED")
    print("OK")

main()
