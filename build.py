#!/usr/bin/env python3
"""src/src.html の %%JPG%% に src/blueprint.b64 を差し込み、index.html を作り直す。"""
from pathlib import Path

root = Path(__file__).resolve().parent
src = (root / "src" / "src.html").read_text(encoding="utf-8")
jpg = (root / "src" / "blueprint.b64").read_text(encoding="utf-8").strip()
assert src.count("%%JPG%%") == 1, "src.html に %%JPG%% がちょうど1つ必要です"
(root / "index.html").write_text(src.replace("%%JPG%%", jpg), encoding="utf-8")
print("index.html を作成しました")
