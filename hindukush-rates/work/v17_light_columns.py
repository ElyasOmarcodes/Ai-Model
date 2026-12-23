"""Light 6: the three tall panes of version 9 over the brand-banner backdrop of version 2."""
from common import render
import v2_glass_light as back, v9_light_reeded as front
if __name__ == "__main__": render("17-light-columns", "", back.bg, front.fg, {**front.styles, "calm": back.styles["calm"]})
