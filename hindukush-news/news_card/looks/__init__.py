"""Thirty designs for the news card. A design is a function: news -> HTML. Their order is that of the numbers in samples/looks.jpg"""
from .bold import LOOKS as BOLD
from .dark import LOOKS as DARK
from .earth import LOOKS as EARTH
from .light import LOOKS as LIGHT
from .light2 import LOOKS as MORE

ALL = {**LIGHT, **MORE, **DARK, **BOLD, **EARTH}
ORDER = ("horizon dawn spot beacon desk night sheet cloth own corners arc bento flags melt torn "
         "notch disc press arch stack voice geo lens duo rise diag poster fold lower wave").split()
LOOKS = {name: ALL[name] for name in ORDER}
