# -*- coding: utf-8 -*-
"""共用：路徑、讀影片資訊、呼叫 ffmpeg。"""
import json, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VIDEOS, WORK = ROOT / "videos", ROOT / "work"
EXT = {".mp4", ".mov", ".m4v", ".mkv", ".avi", ".webm"}

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass


def die(msg):
    sys.exit("✗ " + msg)


def need_ffmpeg():
    for x in ("ffmpeg", "ffprobe"):
        if not shutil.which(x):
            die(f"找不到 {x}。Mac：brew install ffmpeg；Windows：winget install ffmpeg")


def pick(name=None):
    """沒給檔名就用 videos/ 裡唯一的那支；給檔名可以只打一部分"""
    if name and Path(name).is_file():
        return Path(name)
    fs = sorted(p for p in VIDEOS.glob("*") if p.suffix.lower() in EXT and not p.name.startswith("."))
    if name:
        fs = [p for p in fs if name.lower() in p.name.lower()]
    if len(fs) == 1:
        return fs[0]
    if not fs:
        die("videos/ 裡找不到影片。把要拆的那支放進去再跑一次")
    die("有好幾支，請指定一支：\n  " + "\n  ".join(p.name for p in fs))


def folder(video):
    return WORK / video.stem


def probe(path):
    p = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)], capture_output=True)
    if p.returncode:
        die(f"讀不到 {path.name}，檔案可能沒傳完")
    j = json.loads(p.stdout)
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), None)
    if not v:
        die(f"{path.name} 裡面沒有畫面")
    w, h = v["width"], v["height"]
    rot = next((s.get("rotation", 0) for s in v.get("side_data_list", []) if "rotation" in s), 0)
    if abs(int(rot)) % 180 == 90:
        w, h = h, w
    n, d = (v.get("avg_frame_rate") or "0/1").split("/")
    fps = float(n) / float(d) if float(d) else 0
    return dict(w=w, h=h, fps=fps or 30.0, dur=float(v.get("duration") or j["format"].get("duration") or 0),
                hdr=v.get("color_transfer") in ("arib-std-b67", "smpte2084"))


_filters = None


def has_filter(name):
    global _filters
    if _filters is None:
        _filters = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True).stdout.decode("utf-8", "ignore").split()
    return name in _filters


def sdr_chain(hdr):
    """手機 HDR 直接轉會灰一層，轉回一般螢幕的顏色"""
    if hdr and has_filter("zscale") and has_filter("tonemap"):
        return "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,"
    return ""
