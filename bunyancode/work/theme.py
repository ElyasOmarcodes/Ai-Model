"""What every BunyanCode design shares: the four grounds, which service stands on which, and the 3D blocks."""
import json, pathlib
B = pathlib.Path(__file__).resolve().parent.parent
BLOCKS = json.loads((B / "blocks" / "blocks.json").read_text())
SLOGAN = ("محکم بنیاد،", "هوسا مدیریت")
# ground, text, second text, accent, logo, brick laid, brick to come, card on it
THEME = {
 "green": ("#009458", "#FFFFFF", "#DDF7EC", "#BDFFEB", "horizontal-nodesc-white", "#FFFFFF", "#007A48", "#00834E"),
 "paper": ("#F4F7F6", "#013543", "#4C5F65", "#009458", "horizontal-nodesc-color", "#009458", "#D7E1DE", "#FFFFFF"),
 "navy": ("#013543", "#FFFFFF", "#B9D3D6", "#0FE8B3", "horizontal-nodesc-ondark", "#0FE8B3", "#0A4957", "#04404F"),
 "mint": ("#0FE8B3", "#013543", "#0A4A55", "#013543", "horizontal-nodesc-navy", "#013543", "#0BCB9C", "#3DF0C5"),
}
GROUND = dict(software="navy", web="mint", mobile="paper", network="green", security="navy", ai="paper", cloud="mint", support="green")


def place(name, cx, bottom, w):
    """where to draw a scene so that its solid part is w wide, centred on cx, with its foot at `bottom`: x, y, width, height"""
    d = BLOCKS[name]; x0, y0, x1, y1 = d["solid"]; k = w / (x1 - x0)
    return cx - (x0 + x1) / 2 * k, bottom - y1 * k, d["w"] * k, d["h"] * k
