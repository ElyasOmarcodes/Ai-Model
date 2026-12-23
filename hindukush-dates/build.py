"""python build.py            all designs in Pashto
python build.py 2 5 fa en   designs 2 and 5 in Persian and English"""
import importlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE/"work"))
import kit  # noqa: E402
import numpy as np  # noqa: E402

args = sys.argv[1:]
langs = [a for a in args if a in kit.T] or ["ps"]
nums = [int(a) for a in args if a.isdigit()]
for f in sorted((HERE/"work").glob("d[0-9][0-9]_*.py")):
    n = int(f.stem[1:3])
    if nums and n not in nums:
        continue
    m = importlib.import_module(f.stem)
    if hasattr(m, "make"):                                  # finished in numpy
        pics = [np.clip(m.make(k), 0, 255).round().astype(np.uint8) for k in langs]
    else:
        pics = kit.render([(m.page(k), getattr(m, "STYLES", None), getattr(m, "CALM", None)) for k in langs])
    for k, img in zip(langs, pics):
        name = f"{f.stem[1:].replace('_', '-')}" + ("" if k == "ps" else f"-{k}")
        kit.save(name, m.finish(img) if hasattr(m, "finish") else img, HERE/"output")
        print(name)
