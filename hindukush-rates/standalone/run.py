"""python run.py [ps fa en]  -  reads rates.json and draws the cards into output/ (all three languages by default)."""
import json
import sys
from pathlib import Path

from rate_card import make_all

here = Path(__file__).resolve().parent
data = json.loads((here / "rates.json").read_text(encoding="utf-8"))
langs = sys.argv[1:] or ["ps", "fa", "en"]
for path in make_all(data["prices"], data.get("day"), data.get("date", ""), here / "output", langs=langs).values():
    print(path)
