# -*- coding: utf-8 -*-
"""PET THAT CRT - offline player rebuilder.

Reads the .sb3 project, swaps in any replacement art / audio found in the
"替换素材" folder, and writes a playable player next to this script:

    PET_THAT_CRT.html    double-click to play
    js/                  runtime + the audio engine patch

Why this exists (two problems with the old 重新打包.bat):

1. NO SOUND. The bundled scratch-vm contains no audio engine (scratch-audio is
   an external module in that build). With no engine attached, scratch-vm skips
   every sound with only a console warning, so the game ran mute. The player now
   ships js/crt-audio.js, decodes audio itself and calls vm.attachAudioEngine().

2. NOT OFFLINE. The old script only base64-stuffed the .sb3 into the HTML while
   the page still loaded js/scratch-*.js from disk, so the "single file" was not
   actually self-contained. Runtime scripts are now copied next to the HTML and
   the folder works on its own.

MP3 sounds are converted to WAV: browser decoding of these tiny MP3s is
unreliable (it can hang and then stall project loading), while the WAV decoder
here is exact.

Usage:
    python repack_player.py                      (defaults, replaces 替换素材)
    python repack_player.py --assets <folder>    (use a different素材 folder)
    python repack_player.py --no-replace         (ignore replacement assets)
"""
import argparse
import base64
import csv
import hashlib
import io
import json
import os
import struct
import sys
import zipfile

sys.stdout.reconfigure(encoding="utf-8")

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_SB3 = os.path.join(HERE, "PET_THAT_CRT.sb3")
DEFAULT_TEMPLATE = os.path.join(HERE, "player_template.html")
# Where the exported replacement assets live, if the user keeps them nearby.
ASSET_CANDIDATES = (
    os.path.join(HERE, "替换素材"),
    r"C:\Users\mlxxz\Downloads\CRT桌宠_替换素材",
)


def log(msg):
    print(msg)


def md5_bytes(data):
    return hashlib.md5(data).hexdigest()


def find_assets_dir():
    for path in ASSET_CANDIDATES:
        if os.path.isdir(path):
            return path
    return None


# ----------------------------------------------------------------- WAV ----

def make_wav(samples, sample_rate, channels=1):
    """16-bit PCM WAV from a flat float sequence in [-1, 1]."""
    frames = len(samples) // channels
    payload = bytearray(frames * channels * 2)
    pos = 0
    for i in range(frames * channels):
        v = samples[i]
        if v > 1.0:
            v = 1.0
        elif v < -1.0:
            v = -1.0
        struct.pack_into("<h", payload, pos, int(v * 32767.0))
        pos += 2
    byte_rate = sample_rate * channels * 2
    header = b"RIFF" + struct.pack("<I", 36 + len(payload)) + b"WAVE"
    header += b"fmt " + struct.pack("<IHHIIHH", 16, 1, channels, sample_rate,
                                    byte_rate, channels * 2, 16)
    header += b"data" + struct.pack("<I", len(payload))
    return header + bytes(payload)


def read_wav_info(data):
    """(rate, channels, sample_count, format) of a PCM/float WAV, or None."""
    if len(data) < 44 or data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        return None
    offset = 12
    fmt = None
    data_len = 0
    while offset + 8 <= len(data):
        cid = data[offset:offset + 4]
        size = struct.unpack("<I", data[offset + 4:offset + 8])[0]
        body = offset + 8
        if body + size > len(data):
            size = len(data) - body
        if cid == b"fmt " and size >= 16:
            audio_format, channels, rate = struct.unpack("<HHI", data[body:body + 8])
            bits = struct.unpack("<H", data[body + 14:body + 16])[0]
            if audio_format == 0xFFFE and size >= 26:
                audio_format = struct.unpack("<H", data[body + 24:body + 26])[0]
            fmt = (audio_format, channels, rate, bits)
        elif cid == b"data":
            data_len = size
        offset = body + size + (size & 1)
    if not fmt:
        return None
    audio_format, channels, rate, bits = fmt
    frame = max(1, (bits // 8) * channels)
    return {"rate": rate, "channels": channels, "sampleCount": data_len // frame}


def decode_to_wav(data, target_rate=48000):
    """Decode WAV/MP3/OGG to 16-bit mono WAV. Returns (bytes, error)."""
    try:
        import numpy as np
        import soundfile as sf
    except Exception as exc:
        return None, "numpy/soundfile 不可用 (%s)" % exc

    try:
        samples, rate = sf.read(io.BytesIO(data), dtype="float32", always_2d=True)
    except Exception as exc:
        return None, "解码失败: %s" % exc

    if samples.size == 0:
        return None, "音频为空"

    mono = samples.mean(axis=1)
    if rate != target_rate:
        count = int(round(len(mono) * target_rate / float(rate)))
        if count < 1:
            return None, "音频太短"
        src = np.linspace(0, len(mono) - 1, num=count, dtype=np.float64)
        mono = np.interp(src, np.arange(len(mono)), mono).astype("float32")
        rate = target_rate

    return make_wav([float(v) for v in mono], int(rate), 1), None


# -------------------------------------------------------- sb3 handling ----

def load_project(sb3_path):
    with zipfile.ZipFile(sb3_path) as zf:
        project = json.loads(zf.read("project.json").decode("utf-8"))
        assets = {n: zf.read(n) for n in zf.namelist() if n != "project.json"}
    return project, assets


def build_sb3_bytes(project, assets):
    """Serialise the patched project to bytes, in memory.

    In memory on purpose: an earlier version wrote this to the same path as the
    source .sb3 and destroyed the original project.
    """
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        zf.writestr("project.json",
                    json.dumps(project, ensure_ascii=False, separators=(",", ":")))
        for name, payload in assets.items():
            zf.writestr(name, payload)
    return buf.getvalue()


def replace_asset(assets, old_name, new_bytes, ext):
    digest = md5_bytes(new_bytes)
    new_name = digest + ext
    assets[new_name] = new_bytes
    if old_name and old_name != new_name and old_name in assets:
        del assets[old_name]
    return digest, new_name


def convert_mp3_sounds(project, assets):
    """Convert every MP3 sound into a WAV asset so decoding always works."""
    changes = []
    for target in project.get("targets", []):
        for sound in target.get("sounds", []):
            md5ext = sound.get("md5ext") or ""
            if not md5ext.lower().endswith(".mp3"):
                continue
            payload = assets.get(md5ext)
            if payload is None:
                continue
            wav, err = decode_to_wav(payload, 48000)
            if wav is None:
                log("  ! %s/%s 保持 mp3: %s" % (target.get("name"), sound.get("name"), err))
                continue
            info = read_wav_info(wav)
            digest, new_name = replace_asset(assets, md5ext, wav, ".wav")
            sound.update({"assetId": digest, "dataFormat": "wav", "md5ext": new_name,
                          "rate": info["rate"], "sampleCount": info["sampleCount"]})
            changes.append((target.get("name"), sound.get("name"), md5ext, new_name))
    return changes


# -------------------------------------------------- replacement assets ----

def read_csv_rows(folder):
    for name in ("00_替换清单_图片.csv", "00_替换清单_音效.csv"):
        path = os.path.join(folder, name)
        if not os.path.isfile(path):
            continue
        with open(path, encoding="utf-8-sig", newline="") as fh:
            for row in csv.DictReader(fh):
                yield name, row


def apply_replacements(project, assets, folder):
    """Swap in any file from the 替换素材 folder that actually exists."""
    index = {}
    for target in project.get("targets", []):
        tname = target.get("name")
        for costume in target.get("costumes", []):
            index[(tname, "costume", costume.get("name"))] = costume
        for sound in target.get("sounds", []):
            index[(tname, "sound", sound.get("name"))] = sound

    applied = []
    for csv_name, row in read_csv_rows(folder):
        tname = (row.get("角色(target)") or "").strip()
        if csv_name.endswith("图片.csv"):
            item_name = (row.get("造型名(costume)") or "").strip()
            kind = "costume"
        else:
            item_name = (row.get("音效名") or "").strip()
            kind = "sound"
        rel = (row.get("替换用文件") or "").strip().replace("\\", "/")
        if not (tname and item_name and rel):
            continue
        entry = index.get((tname, kind, item_name))
        if entry is None:
            continue
        src = os.path.join(folder, *rel.split("/"))
        if not os.path.isfile(src):
            continue
        with open(src, "rb") as fh:
            payload = fh.read()

        ext = os.path.splitext(src)[1].lower()
        old_name = entry.get("md5ext")
        if kind == "sound":
            if ext in (".mp3", ".ogg"):
                payload, err = decode_to_wav(payload, 48000)
                if payload is None:
                    log("  ! 跳过 %s/%s (%s)" % (tname, item_name, err))
                    continue
                ext = ".wav"
            info = read_wav_info(payload)
            digest, new_name = replace_asset(assets, old_name, payload, ext)
            entry.update({"assetId": digest, "dataFormat": ext.lstrip("."),
                          "md5ext": new_name})
            if info:
                entry["rate"] = info["rate"]
                entry["sampleCount"] = info["sampleCount"]
        else:
            digest, new_name = replace_asset(assets, old_name, payload, ext)
            entry["assetId"] = digest
            entry["dataFormat"] = ext.lstrip(".")
            entry["md5ext"] = new_name
        applied.append("%s/%s <- %s" % (tname, item_name, rel))
    return applied


# -------------------------------------------------------------- player ----

def build_player(template_path, sb3_bytes, out_dir):
    with open(template_path, encoding="utf-8") as fh:
        template = fh.read()
    if "__B64__" not in template:
        raise SystemExit("模板缺少 __B64__ 占位符: %s" % template_path)
    html = template.replace("__B64__", base64.b64encode(sb3_bytes).decode("ascii"))
    os.makedirs(out_dir, exist_ok=True)
    html_path = os.path.join(out_dir, "PET_THAT_CRT.html")
    if os.path.isfile(html_path):
        backup = os.path.join(out_dir, "PET_THAT_CRT.旧版备份.html")
        if not os.path.isfile(backup):
            import shutil
            shutil.copy2(html_path, backup)
            log("旧版播放器已备份为 %s" % os.path.basename(backup))
    with open(html_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(html)
    return html_path


def copy_runtime(out_dir):
    js_src = os.path.join(HERE, "js")
    js_dst = os.path.join(out_dir, "js")
    os.makedirs(js_dst, exist_ok=True)
    copied = []
    for name in sorted(os.listdir(js_src)):
        if not name.endswith(".js"):
            continue
        with open(os.path.join(js_src, name), "rb") as src:
            payload = src.read()
        with open(os.path.join(js_dst, name), "wb") as dst:
            dst.write(payload)
        copied.append(name)
    return copied


def main(argv=None):
    parser = argparse.ArgumentParser(description="PET THAT CRT 重新打包")
    parser.add_argument("--sb3", default=DEFAULT_SB3)
    parser.add_argument("--template", default=DEFAULT_TEMPLATE)
    parser.add_argument("--assets", default=None,
                        help="替换素材目录；省略则自动查找")
    parser.add_argument("--no-replace", action="store_true", help="忽略替换素材")
    parser.add_argument("--out", default=HERE, help="输出目录")
    parser.add_argument("--keep-sb3", action="store_true",
                        help="另外输出补丁后的 sb3（PET_THAT_CRT.补丁版.sb3）")
    args = parser.parse_args(argv)

    if not os.path.isfile(args.sb3):
        raise SystemExit("找不到工程文件: %s" % args.sb3)
    if not os.path.isfile(args.template):
        raise SystemExit("找不到播放器模板: %s" % args.template)
    source = os.path.abspath(args.sb3)

    log("工程: %s" % source)
    project, assets = load_project(source)
    log("目标 %d 个, 资源 %d 个" % (len(project.get("targets", [])), len(assets)))

    mp3_changes = convert_mp3_sounds(project, assets)
    if mp3_changes:
        log("MP3 -> WAV: %d 个" % len(mp3_changes))
        for tname, sname, old, new in mp3_changes:
            log("  %s/%s  %s -> %s" % (tname, sname, old, new))

    if args.no_replace:
        log("按要求跳过替换素材")
    else:
        folder = args.assets or find_assets_dir()
        if folder and os.path.isdir(folder):
            applied = apply_replacements(project, assets, folder)
            log("替换素材 (%s): %d 个" % (folder, len(applied)))
            for line in applied[:40]:
                log("  " + line)
            if len(applied) > 40:
                log("  ... 另外 %d 个" % (len(applied) - 40))
        else:
            log("没有找到替换素材目录，只更新播放器")

    sb3_bytes = build_sb3_bytes(project, assets)
    log("补丁后的工程: %.2f MB" % (len(sb3_bytes) / 1048576.0))

    if args.keep_sb3:
        patched = os.path.join(args.out, "PET_THAT_CRT.补丁版.sb3")
        with open(patched, "wb") as fh:
            fh.write(sb3_bytes)
        log("补丁版工程: %s" % patched)

    html_path = build_player(args.template, sb3_bytes, args.out)
    copied = copy_runtime(args.out)
    log("运行期文件: %s" % ", ".join(copied))
    log("播放器: %s" % html_path)
    log("完成。双击 %s 即可。" % os.path.basename(html_path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
