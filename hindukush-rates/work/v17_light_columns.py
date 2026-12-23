"""Light 6: three tall panes over the brand-banner backdrop. The design itself lives in ../standalone, the package that also runs on its own."""
import re, subprocess, sys, cv2
from common import *
sys.path.insert(0, str(R/"standalone")); from rate_card import card, layout, glass
if __name__ == "__main__":
    n = str(HTML/"17-light-columns"); page = layout.page(RATES, card.WEEK, card._day(DAY), DATE).replace((layout.A/"fonts").as_uri(), (R/"fonts").as_uri())
    open(n+".html", "w").write(re.sub(r'data-glass="(\w+)"', r"""data-glass='{"style":"\1"}'""", page))
    env = {"NODE_PATH": subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip(), **os.environ}; subprocess.run(["node", str(R/"work/shot.js"), n+".html", n], check=True, env=env)
    img = glass.compose(cv2.imread(n+"-bg.png"), cv2.imread(n+"-fg.png", cv2.IMREAD_UNCHANGED), json.load(open(n+".json")), layout.STYLES, layout.CALM); cv2.imwrite(str(R/"output/17-light-columns.png"), img)
