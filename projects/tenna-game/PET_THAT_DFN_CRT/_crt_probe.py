# -*- coding: utf-8 -*-
"""Headless probe for PET_THAT_CRT player: press/hold/release on a touch mask
and report the game state each second."""
import argparse, base64, glob, json, os, subprocess, tempfile, time, urllib.request
import websocket

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
VARS = ["HeadPat", "bellay", "plush", "h_sleep_time", "b_sleep_timer", "mad_timer", "sad_timer"]
PROBE_JS = """(function(){
  var vm=window.vm, m=vm.runtime.ioDevices.mouse, st=vm.runtime.getTargetForStage(), v={};
  %s.forEach(function(k){ for(var id in st.variables){ if(st.variables[id].name===k){v[k]=Number(st.variables[id].value);} }});
  var t=vm.runtime.targets.filter(function(z){return (z.getName?z.getName():z.sprite.name)==='tenna';})[0];
  return {down:m.getIsDown(), mx:Math.round(m.getScratchX()), my:Math.round(m.getScratchY()),
          cos:t.sprite.costumes[t.currentCostume].name, vars:v};})()""" % json.dumps(VARS)


def stub_page(src, dst):
    s = open(src, "r", encoding="utf-8", errors="replace").read()
    s = s.replace("if (window.CRTAudioEngine) {", "if (false && window.CRTAudioEngine) {")
    open(dst, "w", encoding="utf-8", newline="").write(s)
    return dst


class Browser(object):
    def __init__(self, page, port):
        self.port = port
        self.prof = tempfile.mkdtemp(prefix="crtprobe_")
        url = "file:///" + page.replace("\\", "/")
        self.p = subprocess.Popen([EDGE, "--headless=new", "--remote-debugging-port=%d" % port,
            "--user-data-dir=" + self.prof, "--window-size=1024,768", "--no-first-run",
            "--no-default-browser-check", "--no-sandbox", "--enable-unsafe-swiftshader",
            "--allow-file-access-from-files", "--mute-audio",
            "--autoplay-policy=no-user-gesture-required", "--remote-allow-origins=*", url],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        lst = None
        for _ in range(200):
            try:
                with urllib.request.urlopen("http://127.0.0.1:%d/json/list" % port, timeout=10) as r:
                    lst = json.loads(r.read().decode("utf-8"))
                if any(t.get("type") == "page" for t in lst):
                    break
            except Exception:
                pass
            time.sleep(0.5)
        pg = [t for t in lst if t.get("type") == "page"][0]
        self.ws = websocket.create_connection(pg["webSocketDebuggerUrl"], timeout=60, suppress_origin=True)
        self.ws.settimeout(60)
        self.n = 0
        for _ in range(400):
            if self.js("(function(){var s=document.getElementById('start');return s?s.style.display:null;})()") == "flex":
                break
            time.sleep(0.5)
        self.rect = self.js("""(function(){var r=document.getElementById('stage').getBoundingClientRect();
            return {l:r.left,t:r.top,w:r.width,h:r.height};})()""")

    def cmd(self, m, params=None):
        self.n += 1
        mid = self.n
        self.ws.send(json.dumps({"id": mid, "method": m, "params": params or {}}))
        while True:
            r = json.loads(self.ws.recv())
            if r.get("id") == mid:
                return r

    def js(self, e):
        r = self.cmd("Runtime.evaluate", {"expression": e, "returnByValue": True})
        res = r.get("result", {})
        if "exceptionDetails" in res:
            return {"EXC": res["exceptionDetails"].get("exception", {}).get("description", "?")[:200]}
        return res.get("result", {}).get("value")

    def state(self):
        return self.js(PROBE_JS)

    def css(self, sx, sy):
        r = self.rect
        return (r["l"] + r["w"] / 2 + sx * (r["w"] / 480.0),
                r["t"] + r["h"] / 2 - sy * (r["h"] / 360.0))

    def move(self, x, y):
        self.cmd("Input.dispatchMouseEvent", {"type": "mouseMoved", "x": x, "y": y})

    def press(self, x, y):
        self.cmd("Input.dispatchMouseEvent", {"type": "mousePressed", "x": x, "y": y,
                                              "button": "left", "buttons": 1, "clickCount": 1})

    def release(self, x, y):
        self.cmd("Input.dispatchMouseEvent", {"type": "mouseReleased", "x": x, "y": y,
                                              "button": "left", "buttons": 0, "clickCount": 1})

    def shot(self, path):
        d = self.cmd("Page.captureScreenshot", {"format": "png"}).get("result", {}).get("data")
        if d:
            open(path, "wb").write(base64.b64decode(d))
        return path

    def start(self):
        self.js("document.getElementById('start').click()")

    def close(self):
        try:
            self.ws.close()
        except Exception:
            pass
        self.p.terminate()
        try:
            self.p.wait(timeout=8)
        except Exception:
            self.p.kill()


TARGETS = {"head": (0, 60), "plush": (-189, 14), "bellay": (0, -60), "empty": (200, 150)}


def line(tag, t, st):
    return "%-8s t=%2d %s" % (tag, t, json.dumps(st, ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--page", required=True)
    ap.add_argument("--target", default="head")
    ap.add_argument("--hold", type=int, default=18)
    ap.add_argument("--after", type=int, default=12)
    ap.add_argument("--port", type=int, default=9800)
    ap.add_argument("--settle", type=int, default=4)
    ap.add_argument("--stub", action="store_true")
    a = ap.parse_args()
    page = a.page
    if a.stub:
        page = stub_page(page, os.path.join(os.path.dirname(os.path.abspath(page)), "_crt_probe_page.html"))
    b = Browser(page, a.port)
    try:
        print("page:", page, flush=True)
        print("rect:", json.dumps(b.rect), flush=True)
        b.start()
        time.sleep(a.settle)
        sx, sy = TARGETS[a.target]
        cx, cy = b.css(sx, sy)
        print(line("START", 0, b.state()), flush=True)
        b.move(cx, cy)
        time.sleep(0.6)
        print(line("HOVER", 0, b.state()), flush=True)
        b.press(cx, cy)
        for i in range(a.hold):
            time.sleep(1.0)
            print(line("HOLD", i + 1, b.state()), flush=True)
        b.release(cx, cy)
        print(line("RELEASE", 0, b.state()), flush=True)
        for i in range(a.after):
            time.sleep(1.0)
            print(line("AFTER", i + 1, b.state()), flush=True)
        print("logs:", json.dumps(b.js("(window.LOGS||[]).slice(-6)"), ensure_ascii=False), flush=True)
    finally:
        b.close()


if __name__ == "__main__":
    main()
