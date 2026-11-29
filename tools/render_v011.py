#!/usr/bin/env python3
"""V011 寝てるとき／起きてるとき｜A：ギャップ（対比）
前半 IMG_2746（11/24 21:29、寝ている）＋ 後半 IMG_2824（11/28 11:57、起きている・V010と同素材）
最後は上下2分割の静止画。IMG_2824 の服のロゴはぼかす。
使い方: python3 tools/render_v011.py <素材フォルダ> <出力フォルダ> <作業フォルダ>
"""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from louis_edit import Editor, text, catch  # noqa: E402
from render_v010 import BLUR  # noqa: E402

TOP = "h*0.12"


def label(s):
    return text(s, 0, 99, 80, TOP)


def part_sleep(e):
    e.seg(0.0, 2.8, 1.0, [label("寝てるとき"), text("抱っこ", 0.3, 9, 120)])
    e.seg(9.0, 12.5, 2.0, [label("寝てるとき"), text("お腹をつついても", size=96),
                           text("無反応", 0.8, 9, 120, "h*0.60+130")])
    e.seg(25.4, 28.0, 1.0, [label("寝てるとき"), text("肉球もされるがまま", size=96)])


def part_awake(e, end_png):
    e.seg(0.0, 2.4, 1.0, [BLUR, label("起きてるとき"), text("抱っこ", 0.3, 9, 120)])
    e.seg(3.0, 12.0, 2.5, [BLUR, label("起きてるとき"), text("ご主人のご機嫌取り中…", size=90),
                           text("（されるがまま）", 0.8, 9, 80, "h*0.60+120")])
    e.seg(13.5, 15.0, 1.0, [BLUR, label("起きてるとき"), text("…そろそろ限界", size=110)])
    e.seg(15.0, 16.3, 0.6, [BLUR, label("起きてるとき"), text("ガブッ", size=150)])
    e.seg(20.6, 21.8, 1.0, [BLUR, label("起きてるとき"), text("脱走", size=150)])
    e.image(end_png, 2.8, [text("寝てるとき", 0, 9, 72, "h*0.05"), text("起きてるとき", 0, 9, 72, "h*0.55"),
                           text("同じ猫です", 0.5, 9, 110, "h*0.38"), catch(0.9)])


def run(a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)


if __name__ == "__main__":
    src_dir, out_dir, work = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    a = str(next(src_dir.glob("*IMG_2746.mov")))
    b = str(next(src_dir.glob("*IMG_2824.mov")))
    work.mkdir(parents=True, exist_ok=True)
    end_png = work / "end.png"
    run(["-ss", "26.0", "-i", a, "-frames:v", "1", "-vf", "scale=1080:1920", str(work / "a.png")])
    run(["-ss", "16.8", "-i", b, "-frames:v", "1", "-vf", "scale=1080:1920", str(work / "b.png")])
    run(["-i", str(work / "a.png"), "-i", str(work / "b.png"), "-filter_complex",
         "[0]crop=1080:960:0:200[t];[1]crop=1080:960:0:260[u];[t][u]vstack,drawbox=y=957:w=iw:h=6:color=white:t=fill",
         str(end_png)])

    vid, title = "V011", "寝てるとき起きてるとき"
    base = out_dir / f"{vid}_{title}"
    base.mkdir(parents=True, exist_ok=True)
    sheets = []
    for mode, suffix in (("full", "テロップあり"), ("notext", "テロップなし")):
        p1, p2 = work / f"p1_{mode}.mp4", work / f"p2_{mode}.mp4"
        e1 = Editor(a, p1, landscape_cx=None, mode=mode)
        part_sleep(e1)
        e1.render()
        e2 = Editor(b, p2, landscape_cx=None, mode=mode)
        part_awake(e2, str(end_png))
        e2.render()
        lst = work / f"list_{mode}.txt"
        lst.write_text(f"file '{p1}'\nfile '{p2}'\n")
        run(["-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", "-movflags", "+faststart",
             str(base / f"{vid}_{title}_{suffix}.mp4")])
        sheets = [e1.telop_sheet("前半（IMG_2746）"), e2.telop_sheet("後半（IMG_2824）")]
    (base / f"{vid}_{title}_カット表.md").write_text(f"# {vid} {title}\n\n" + "\n\n".join(sheets), encoding="utf-8")
    print("done", base)
