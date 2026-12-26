# -*- coding: utf-8 -*-
"""把一支影片的每一格攤開：一秒一張圖，外加一張空白筆記表。

python3 scripts/look.py                     videos/ 裡唯一的那支
python3 scripts/look.py 檔名 --from 3 --to 9   只看第 3 到第 9 秒
"""
import argparse, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from common import *

SAME = 0.4      # 平均亮度差低於這個數字，當作跟上一格一樣
PER = 32        # 一張圖最多放幾格（60 格的影片一秒會分兩張）


def times(video, info):
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts_time", "-of", "csv=p=0", str(video)], capture_output=True, text=True)
    t = sorted(float(x.strip().strip(",")) for x in p.stdout.split() if x.strip(",") not in ("", "N/A"))
    return [x - t[0] for x in t] if t else []


def frames(video, info, w, h):
    """一格一格讀出來，不補格、不跳格"""
    vf = f"{sdr_chain(info['hdr'])}scale={w}:{h}:flags=area,format=rgb24"
    for sync in (["-fps_mode", "passthrough"], ["-vsync", "0"]):       # 新舊版 ffmpeg 的寫法不同
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(video), "-map", "0:v:0", "-vf", vf, *sync, "-f", "rawvideo", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        size, got = w * h * 3, 0
        while True:
            b = p.stdout.read(size)
            if len(b) < size:
                break
            got += 1
            yield np.frombuffer(b, np.uint8).reshape(h, w, 3)
        err = p.stderr.read().decode("utf-8", "ignore")
        p.wait()
        if got:
            return
    die("ffmpeg 讀不出畫面：\n" + err[-800:])


def find_cuts(d, c):
    """疑似換鏡頭：這一格的變化要夠大，也要比前後幾格突出。只是提示，最後用眼睛確認"""
    out = []
    for i in range(1, len(d)):
        near = [d[j] for j in range(max(1, i - 6), min(len(d), i + 7)) if j != i]
        base = float(np.median(near)) if near else 0
        if d[i] > 14 and d[i] > base * 2.2 + 4 and c[i] > .18 and (not out or i - out[-1] > 1):
            out.append(i)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video", nargs="?")
    ap.add_argument("--from", dest="a", type=float, default=0)
    ap.add_argument("--to", dest="b", type=float, default=1e9)
    o = ap.parse_args()
    need_ffmpeg()
    v = pick(o.video)
    info = probe(v)
    tall = info["h"] > info["w"]
    cols = 8 if tall else 5
    w = 200 if tall else 320
    h = max(2, round(w * info["h"] / info["w"]))
    if not tall and h > 260:                                    # 方形或 4:3
        cols, w = 7, 230
        h = round(w * info["h"] / info["w"])
    out = folder(v)
    out.mkdir(parents=True, exist_ok=True)
    for f in out.glob("sec_*.jpg"):
        f.unlink()

    ts = times(v, info)
    font, small = ImageFont.load_default(size=17), ImageFont.load_default(size=14)
    keep, diff, col = [], [], []
    prev = ph = None
    for i, f in enumerate(frames(v, info, w, h)):
        g = np.asarray(Image.fromarray(f).resize((48, 48), Image.BOX), np.float32)
        gray = g @ np.float32([.299, .587, .114])
        hist = np.concatenate([np.histogram(g[..., k], 16, (0, 256))[0] for k in range(3)]) / (48 * 48 * 3)
        diff.append(0.0 if prev is None else float(np.abs(gray - prev).mean()))
        col.append(0.0 if ph is None else float(np.abs(hist - ph).sum() / 2))
        prev, ph = gray, hist
        t = ts[i] if i < len(ts) else i / info["fps"]
        keep.append((i, t, f if o.a <= t < o.b else None))
    n = len(keep)
    if n != len(ts):                                            # 時間碼對不上就用平均格率
        keep = [(i, i / info["fps"], f) for i, _, f in keep]
    cuts = find_cuts(diff, col)

    secs = {}
    for x in keep:
        if x[2] is not None:
            secs.setdefault(int(x[1]), []).append(x)
    if not secs:
        die("這個範圍裡沒有畫面，檢查 --from 和 --to")
    rows, sheets = [], 0
    for s, fs in secs.items():
        names = []
        for part in range(0, len(fs), PER):
            grp = fs[part:part + PER]
            nr = -(-len(grp) // cols)
            im = Image.new("RGB", (cols * (w + 4) + 4, nr * (h + 26) + 4), (18, 18, 18))
            dr = ImageDraw.Draw(im)
            for k, (i, t, f) in enumerate(grp):
                x, y = 4 + k % cols * (w + 4), 4 + k // cols * (h + 26)
                cut, same = i in cuts, i > 0 and diff[i] < SAME
                im.paste(Image.fromarray(f), (x, y + 22))
                dr.text((x + 2, y + 1), f"{i}", font=font, fill=(255, 90, 70) if cut else (110, 110, 110) if same else (255, 255, 255))
                dr.text((x + w - 54, y + 3), f"{t:6.2f}s", font=small, fill=(150, 150, 150))
                if cut:
                    dr.rectangle((x, y + 22, x + w - 1, y + 21 + h), outline=(255, 70, 50), width=3)
            name = f"sec_{s:03d}" + (f"_{part // PER + 1}" if len(fs) > PER else "") + ".jpg"
            im.save(out / name, quality=88)
            names.append(name)
            sheets += 1
        ids = [x[0] for x in fs]
        rows.append((s, names, len(fs), [i for i in ids if i in cuts], ids[0], ids[-1]))

    note = out / "notes.md"
    if note.exists():                                           # 不蓋掉已經寫好的筆記
        k = 1
        while (out / f"notes_old{k}.md").exists():
            k += 1
        note.rename(out / f"notes_old{k}.md")
    L = [f"# {v.name}", "", "| 秒 | 圖 | 疑似換鏡頭（格） | 看到什麼 |", "|---|---|---|---|"]
    L += [f"| {r[0]} | {' '.join(r[1])} | {' '.join(map(str, r[3])) or '無'} |  |" for r in rows]
    note.write_text("\n".join(L) + "\n", encoding="utf-8")

    print(f"✓ {v.name}：{info['fps']:.2f} 格/秒，攤開 {sum(r[2] for r in rows)} 格，{sheets} 張圖")
    print(f"  圖在 {out}")
    if sheets > 40:
        print("  圖很多，先用 --from 和 --to 挑最想學的那幾秒，比較省用量")


if __name__ == "__main__":
    main()
