"""python run.py [output.png]  -  reads rates.json and draws the card."""
import json
import sys
from pathlib import Path

from rate_card import make_card

data = json.loads((Path(__file__).resolve().parent / "rates.json").read_text(encoding="utf-8"))
print(make_card(data["prices"], data.get("day"), data.get("date", ""), sys.argv[1] if len(sys.argv) > 1 else "rates.png"))
