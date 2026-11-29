#!/usr/bin/env python3
"""V010 抱っこの天使（ただし噛む）｜A：ギャップ（IMG_2824, 11/28 11:57撮影）
服のロゴ（右上）はぼかす。
使い方: python3 tools/render_v010.py <素材フォルダ> <出力フォルダ>
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from louis_edit import Editor, text, catch  # noqa: E402
from render_new5 import Z  # noqa: E402

BLUR = "split[a][b];[b]crop=340:300:740:0,boxblur=25:2[bb];[a][bb]overlay=740:0"


def v010(e):
    e.seg(0.0, 2.8, 1.0, [BLUR, text("抱っこされる天使", size=100)])
    e.seg(3.0, 7.0, 2.0, [BLUR, text("おとなしい…", size=110)])
    e.seg(12.5, 15.0, 1.0, [BLUR, text("…ん？", size=130)])
    e.seg(15.0, 16.3, 0.6, [BLUR, text("ガブッ", size=150)])
    e.seg(20.6, 21.8, 1.0, [BLUR, text("そして脱走", size=110)])
    e.still(16.8, 1.8, [BLUR, Z(1.0, 1.15, 1.8, 0.65, 0.3), text("噛んでません", size=110), catch(0.4)])


if __name__ == "__main__":
    src_dir, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
    vid, title = "V010", "抱っこの天使"
    src = str(next(src_dir.glob("*IMG_2824.mov")))
    base = out_dir / f"{vid}_{title}"
    base.mkdir(parents=True, exist_ok=True)
    for mode, out in (("full", base / f"{vid}_{title}_テロップあり.mp4"),
                      ("notext", base / f"{vid}_{title}_テロップなし.mp4")):
        e = Editor(src, out, landscape_cx=None, mode=mode)
        v010(e)
        e.render()
    (base / f"{vid}_{title}_カット表.md").write_text(e.telop_sheet(f"{vid} {title}（元素材 IMG_2824.mov）"), encoding="utf-8")
    print("done", base)
