"""The brand book -> brand/guidelines/index.html; work/book.js makes the pages (PNG) and the PDF."""
from theme import B, GROUND, SLOGAN, THEME, place
from social import SERVICES
G, N, M, T, INK, SLATE, MIST, PAPER = "#009458", "#013543", "#0FE8B3", "#0A5B6B", "#0B1F26", "#5B6B70", "#D7E1DE", "#F4F7F6"
S = " ".join(SLOGAN); pages = []
L = lambda n, css: f'<img src="../../logo/bunyancode-{n}.svg" style="{css}">'
def block(name, cx, bottom, w):
    x, y, W, _ = place(name, cx, bottom, w)
    return f'<img class="a" src="../../blocks/{name}.webp" style="left:{x:.1f}px;top:{y:.1f}px;width:{W:.1f}px">'
def at(css, body, cls=""): return f'<div class="a {cls}" style="{css}">{body}</div>'
def img(path, css): return f'<img class="a" src="../../{path}" style="{css}">'

def page(th, body, en=None, ps=None, num=True):
    """one page; en, ps = its title in both languages"""
    g, i, e, a, lg, *_ = THEME[th]; n = len(pages) + 1; h = ""
    if en: h += at("left:96px;top:78px", en, "h1") + at("right:96px;top:70px", ps, "h1p")
    if num: h += at("left:96px;bottom:46px", L(lg, "height:44px;display:block;margin-left:-6px")) + at("right:96px;bottom:54px;font:700 24px Sora", str(n))
    pages.append(f'<section class="pg" style="--g:{g};--i:{i};--e:{e};--a:{a}">{body}{h}</section>')

CSS = """
@font-face{font-family:Sora;src:url(../fonts/Sora[wght].ttf);font-weight:100 900}
@font-face{font-family:Manrope;src:url(../fonts/Manrope[wght].ttf);font-weight:200 800}
@font-face{font-family:JBM;src:url(../fonts/JetBrainsMono[wght].ttf);font-weight:100 800}
@font-face{font-family:Vaz;src:url(../fonts/Vazirmatn[wght].ttf);font-weight:100 900}
@page{size:1920px 1080px;margin:0}
*{margin:0;padding:0;box-sizing:border-box}
body{background:#888;font-family:Manrope;-webkit-print-color-adjust:exact}
.pg{position:relative;width:1920px;height:1080px;overflow:hidden;background:var(--g);color:var(--i);break-after:page}
.a{position:absolute}
.h1{font:700 62px/1.1 Sora;letter-spacing:-.035em}
.h1p{font:900 54px/1.3 Vaz;direction:rtl;color:var(--a)}
.big{font:700 100px/1.06 Sora;letter-spacing:-.045em}
.h3{font:700 36px/1.25 Sora;letter-spacing:-.02em}
p{font:500 29px/1.5 Manrope}.two{color:var(--e)}.ac{color:var(--a)}
.ps{font-family:Vaz;direction:rtl}.pp{font:600 30px/1.7 Vaz;direction:rtl}
.mono{font-family:JBM}
"""

# 1 cover
page("green", block("launch", 560, 985, 960) + at("right:96px;top:84px", L("horizontal-nodesc-white", "height:96px;display:block")) +
     at("right:96px;top:356px;font:900 128px/1.25 Vaz;direction:rtl", f"{SLOGAN[0]}<br>{SLOGAN[1]}") +
     at("right:100px;top:716px;font:700 50px Sora;letter-spacing:-.02em", "Brand guidelines") + at("right:98px;top:786px;font:700 44px Vaz;direction:rtl", "د برانډ لارښود"), num=False)
# 2 contents
CONT = [("Our name", "زموږ نوم"), ("What we stand for", "زموږ ارزښتونه"), ("Slogan and voice", "شعار او خبرې"), ("The mark", "نښه"), ("Logo versions", "د لوګو بڼې"), ("Clear space and size", "خالي ځای او اندازه"), ("Colours", "رنګونه"), ("Four grounds", "څلور شالیدونه"),
        ("Typefaces", "لیکبڼې"), ("The blocks", "بلاکونه"), ("Eight services", "اته خدمتونه"), ("Building a design", "د ډیزاین جوړښت"), ("Logo misuse", "د لوګو ناسم کارول"), ("Stationery", "دفتري پاڼې"), ("Social media", "ټولنیزې شبکې"), ("Web and app", "وېب او اپلېکېشن")]
b = ""
for i, (e, p) in enumerate(CONT):
    x, y = 96 + (i // 8) * 892, 216 + (i % 8) * 92
    b += at(f"left:{x}px;top:{y}px;width:836px;height:92px;border-top:3px solid {N};display:flex;align-items:center;gap:28px", f'<span style="font:700 30px Sora;color:{G};width:52px">{i + 3}</span><span style="font:700 34px Sora;letter-spacing:-.02em;flex:1">{e}</span><span class="ps" style="font-weight:800;font-size:33px">{p}</span>')
page("paper", b, "Contents", "منځپانګه")
# 3 name
page("paper", at(f"right:0;top:0;width:860px;height:1080px;background:{N}", "") + block("software", 1490, 850, 640) +
     at("left:96px;top:270px;width:860px", f'<div class="big">Bunyan</div><p style="font-size:36px;margin-top:26px">In Arabic, <span class="ps" style="font-weight:700">بنیان</span> is a building: a structure that stands because every part is set firmly on the one below.</p>'
        '<p style="font-size:36px;margin-top:26px">We build software in the same way. Bunyan is the structure, Code is the material.</p>') +
     at("left:96px;top:764px;width:860px;font-weight:700;font-size:38px;line-height:1.7", f'<span class="ac">بنیان</span> یعنې ودانۍ. موږ سافټویر داسې جوړوو لکه محکمه ودانۍ: لومړی بنیاد، بیا هره برخه پر خپل ځای.', "ps"), "Our name", '<span style="color:#0FE8B3">زموږ نوم</span>')
# 4 values
V = [("Solid", "ټینګ", "The structure comes first. What we build holds under daily use.", "navy"), ("Precise", "دقیق", "Clean code and clear interfaces. Every line has a reason.", "green"),
     ("Open", "رڼ", "Honest estimates, plain language and documents you can read.", "paper"), ("Forward", "مخکښ", "We keep learning and choose tools that will last.", "mint")]
b = at("left:96px;top:196px;width:1500px;font:700 60px/1.18 Sora;letter-spacing:-.03em", "We build reliable software that a business can stand on.")
for i, (e, p, t, th) in enumerate(V):
    c = THEME[th]; h = 372 + i * 76                                     # the four stand like steps
    b += at(f"left:{i * 480}px;top:{1080 - h - 124}px;width:480px;height:{h + 124}px;background:{c[0] if th != 'paper' else '#fff'};color:{c[1]};padding:38px 44px", f'<div style="display:flex;justify-content:space-between;align-items:baseline"><span style="font:700 46px Sora;letter-spacing:-.03em">{e}</span><span class="ps" style="font-weight:900;font-size:40px">{p}</span></div><p style="margin-top:20px">{t}</p>')
page("paper", b, "What we stand for", "زموږ ارزښتونه", num=False)
# 5 slogan, voice
W3 = [("Calm", "We say what we deliver and show the result."), ("Clear", "Exact words, short sentences, then an explanation."), ("Warm", "We talk like an engineer who cares. No hype.")]
b = at("right:96px;top:226px;font:900 176px/1.22 Vaz;direction:rtl", f"{SLOGAN[0]}<br>{SLOGAN[1]}") + at("left:96px;top:290px;width:560px;font:700 50px/1.25 Sora;letter-spacing:-.03em", "A solid foundation, effortless management.")
b += at("left:96px;top:520px;width:520px", '<p>Lay the foundation well once, and nothing after it is hard.</p>')
for i, (h, t) in enumerate(W3): b += at(f"left:{96 + i * 592}px;top:748px;width:544px;border-top:4px solid #fff;padding-top:24px", f'<div class="h3">{h}</div><p class="two" style="margin-top:8px">{t}</p>')
page("green", b, "Slogan and voice", "شعار او خبرې")
# 6 mark
F = [(N, "Navy face", "Foundation", "بنیاد"), (G, "Green face", "Structure", "جوړښت"), (M, "Mint face", "Growth", "وده")]
b = at("left:0;top:0;width:820px;height:1080px;background:#fff", "") + at("left:150px;top:206px", L("mark-color", "height:720px")) + at("left:916px;top:214px;width:908px", '<p style="font-size:36px">A letter B, folded from three faces into one solid block. The window inside opens on the code symbol, because code is at the heart of what we build.</p>')
for i, (c, e, t, p) in enumerate(F): b += at(f"left:916px;top:{474 + i * 142}px;width:908px;height:142px;display:flex;align-items:center;gap:36px;border-top:3px solid {MIST}", f'<i style="width:96px;height:80px;background:{c};clip-path:polygon(18px 0,78px 0,100% 18px,100% 62px,78px 100%,18px 100%,0 62px,0 18px)"></i><span class="h3" style="width:270px">{e}</span><span class="two" style="font:600 33px Manrope;flex:1">{t}</span><span class="ps ac" style="font-weight:900;font-size:40px">{p}</span>')
page("paper", b, None, None); pages[-1] = pages[-1].replace("</section>", at("left:916px;top:78px", "The mark", "h1") + at("right:96px;top:70px", "نښه", "h1p") + "</section>")
# 7 versions, full bleed
cell = lambda x, y, w, h, bg, im, tx, c: at(f"left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{bg};display:flex;align-items:center;justify-content:center", im + f'<span class="a" style="left:40px;bottom:30px;font:600 27px Sora;color:{c}">{tx}</span>')
b = cell(0, 0, 1200, 600, "#fff", L("horizontal-color", "width:860px"), "Main logo", N) + cell(1200, 0, 720, 600, N, L("stacked-ondark", "width:470px"), "Stacked, on navy", "#fff")
b += cell(0, 600, 640, 480, G, L("horizontal-nodesc-white", "width:470px"), "White, on green", "#fff") + cell(640, 600, 560, 480, M, L("mark-navy", "height:330px"), "Navy, on mint", N) + cell(1200, 600, 720, 480, PAPER, L("horizontal-nodesc-black", "width:470px"), "Black, for one-colour print", N)
page("paper", b, num=False)
# 8 clear space
b = at("left:96px;top:236px;width:1010px;height:560px;background:#fff;display:flex;align-items:center;justify-content:center", f'<div style="position:relative;outline:3px dashed {G}">{L("horizontal-color", "width:820px;display:block")}</div>')
b += at("left:1190px;top:236px;width:634px", '<div class="h3">Clear space</div><p style="margin-top:10px">Leave at least the width of the navy face free on every side. The files we supply already include it.</p><div class="pp" style="margin-top:14px">د لوګو هرې خوا ته لږ تر لږه د سرمه‌يي مخ د پلنوالي په اندازه ځای خالي پرېږدئ.</div>')
for i, (n, w, t, d) in enumerate((("horizontal-color", 190, "Horizontal", "140 px, 30 mm"), ("stacked-color", 104, "Stacked", "80 px, 20 mm"), ("mark-color", 40, "Mark", "16 px, 6 mm"))):
    b += at(f"left:{1190 + (0, 262, 446)[i]}px;top:640px;height:156px;display:flex;flex-direction:column;justify-content:flex-end", L(n, f"width:{w}px;margin-bottom:12px") + f'<span style="font:700 25px Sora">{t}</span><span class="two" style="font:600 24px/1.5 Manrope;white-space:nowrap">{d}</span>')
page("paper", b, "Clear space and size", "خالي ځای او اندازه")
# 9 colours: the width of each column is its share
C = [(PAPER, N, "Paper", "سپین", 40, "#F4F7F6", "244 247 246", "4 1 2 0", "White works too"), (N, "#fff", "Deep Navy", "سرمه‌يي", 30, "#013543", "1 53 67", "95 55 45 55", "Pantone 547 C"), (G, "#fff", "Bunyan Green", "شین", 22, "#009458", "0 148 88", "90 10 85 5", "Pantone 7726 C"), (M, N, "Code Mint", "پودینه‌يي", 8, "#0FE8B3", "15 232 179", "60 0 45 0", "Pantone 3385 C")]
b, x = "", 0
WD = (600, 520, 440, 360)
for (bg, c, e, p, sh, hx, rgb, cm, pt), w in zip(C, WD):
    b += at(f"left:{x}px;top:0;width:{w}px;height:850px;background:{bg};color:{c};padding:0 0 44px {96 if x == 0 else 40}px;display:flex;flex-direction:column;justify-content:flex-end", f'<div style="font:700 104px/1 Sora;letter-spacing:-.05em">{sh}%</div><div class="ps" style="font-weight:900;font-size:40px;direction:ltr;margin-top:34px">{p}</div><div style="font:700 38px/1.3 Sora;letter-spacing:-.02em">{e}</div><div class="mono" style="font-size:25px;line-height:1.6;margin-top:14px;font-weight:500">{hx}<br>RGB {rgb}<br>CMYK {cm}<br>{pt}</div>'); x += w
for i, (h, e, c) in enumerate(((T, "Deep Teal", "#fff"), (INK, "Ink", "#fff"), (SLATE, "Slate", "#fff"), (MIST, "Mist", N))):
    b += at(f"left:{i * 480}px;top:850px;width:480px;height:230px;background:{h};color:{c};padding:0 0 36px {96 if i == 0 else 40}px;display:flex;flex-direction:column;justify-content:flex-end", f'<span style="font:700 31px Sora">{e}</span><span class="mono" style="font-size:25px;margin-top:4px">{h}</span>')
page("paper", b, num=False); pages[-1] = pages[-1].replace("</section>", at("left:96px;top:78px", "Colours", "h1") + "</section>")
# 10 grounds
b = ""
for i, (k, u) in enumerate((("green", "Launch, slogan, calls to action"), ("paper", "Long text, lists, documents"), ("navy", "Security, engineering, night"), ("mint", "One slide in four, never two in a row"))):
    g, c, e, a, lg, *_ = THEME[k]; sc = dict(green="network", paper="mobile", navy="security", mint="web")[k]
    b += at(f"left:{i * 480}px;top:230px;width:480px;height:850px;background:{g if k != 'paper' else '#fff'}", "") + block(sc, i * 480 + 240, 800, dict(green=390, paper=310, navy=340, mint=370)[k])
    b += at(f"left:{i * 480 + 44}px;top:268px", L(lg, "height:62px;display:block;margin-left:-8px")) + at(f"left:{i * 480 + 44}px;top:852px;width:404px;color:{c}", f'<div class="h3" style="text-transform:capitalize">{k}</div><p style="color:{e};margin-top:6px;line-height:1.4">{u}</p>')
page("paper", b, "Four grounds", "څلور شالیدونه", num=False)
# 11 type
b = at("left:96px;top:216px", '<div style="font:700 236px/1 Sora;letter-spacing:-.06em">Aa</div>') + at("right:96px;top:168px;font:900 224px/1.3 Vaz;direction:rtl;color:#009458", "ابپ")
b += at("left:96px;top:480px;width:820px", '<div class="h3">Sora Bold</div><p>English headlines, the wordmark, numbers and addresses. Set tight, −3 to −5%.</p>') + at("right:96px;top:480px;width:820px;text-align:right", '<div class="h3" style="direction:rtl">Vazirmatn Black</div><div class="pp">د پښتو او دري سرلیکونه او متن. په هر ډیزاین کې پښتو له انګلیسي لویه وي.</div>')
b += at("left:0;top:716px;width:960px;height:364px;background:#fff;padding:52px 60px 0 96px", '<div style="font:600 58px Manrope">Manrope</div><p style="margin-top:8px">English reading text, 400 to 600. Never smaller than 24 px on a social post.</p>') + at(f"left:960px;top:716px;width:960px;height:364px;background:{N};color:#fff;padding:52px 60px", f'<div class="mono" style="font-weight:600;font-size:50px"><span style="color:{M}">const</span> code = "mono"</div><p style="margin-top:14px;color:#B9D3D6">JetBrains Mono is for real code and values only. All four typefaces are free (SIL OFL) and are in brand/fonts.</p>')
page("paper", b, "Typefaces", "لیکبڼې", num=False)
# 12 blocks
R_ = [("One foundation", "Everything stands on the same course of tiles.", "هر شی پر یوه بنیاد ولاړ دی"), ("Cut corners", "Every block has the corner of the mark.", "د هر بلاک کونج د نښې په شان پرې دی"), ("Five colours", "Solid colour, never glass or glow.", "کلک رنګونه، نه شیشه او نه ځلا"), ("One view", "The same camera and light everywhere.", "یو لید او یوه رڼا")]
b = block("city", 1330, 930, 1130)
for i, (e, t, p) in enumerate(R_): b += at(f"left:96px;top:{208 + i * 188}px;width:640px;border-top:3px solid {N};padding-top:14px", f'<div class="h3">{e}</div><p class="two" style="font-size:27px;line-height:1.35">{t}</p><div class="ps ac" style="font-weight:800;font-size:27px;text-align:left;direction:ltr">{p}</div>')
page("paper", b, "The blocks", "بلاکونه")
# 13 services
b = ""
SZ = dict(software=330, web=340, mobile=270, network=390, security=300, ai=390, cloud=270, support=360)
for i, (k, e, p) in enumerate(SERVICES):
    g, c, e2, *_ = THEME[GROUND[k]]; x, y = (3 - i % 4) * 480, (i // 4) * 540
    b += at(f"left:{x}px;top:{y}px;width:480px;height:540px;background:{g}", "") + block(k, x + 240, y + 412, SZ[k]) + at(f"left:{x}px;top:{y + 428}px;width:444px;text-align:right;color:{c}", f'<div class="ps" style="font-weight:900;font-size:33px;line-height:1.3">{p}</div><div style="font:600 23px Sora;color:{e2}">{e}</div>')
page("paper", b, num=False)
# 14 layout
b = img("launch/output/jpg/06-network.jpg", "left:96px;top:216px;width:552px") + at("left:96px;top:216px;width:552px;height:690px;outline:1px solid #0002", "")
for i, (e, t, p) in enumerate((("Name", "The largest thing on the page, in Pashto.", "نوم: تر ټولو لوی، په پښتو"), ("Scene", "One scene only, and a large one.", "یوازې یوه صحنه، لویه"), ("Facts", "Up to four short lines.", "تر څلورو لنډو کرښو"), ("Foundation", "One more brick is laid on every slide.", "په هر سلایډ کې یوه نوې خښته"))):
    b += at(f"left:712px;top:{216 + i * 176}px;width:520px;border-top:3px solid {N};padding-top:12px", f'<div class="h3">{e}</div><p class="two" style="font-size:27px;line-height:1.35">{t}</p><div class="ps ac" style="font-weight:800;font-size:27px;direction:ltr">{p}</div>')
for i, f in enumerate(("01-launch", "02-services", "07-security", "09-cloud")): b += img(f"launch/output/jpg/{f}.jpg", f"left:{1300 + (i % 2) * 272}px;top:{216 + (i // 2) * 350}px;width:256px;height:320px;outline:1px solid #0002")
page("paper", b, "Building a design", "د ډیزاین جوړښت")
# 15 misuse
X = [("transform:scaleX(1.35) scaleY(.75)", "Do not stretch", "مه یې غځوئ"), ("transform:rotate(-14deg)", "Do not turn", "مه یې کږوئ"), ("filter:hue-rotate(160deg)", "Do not recolour", "رنګ یې مه بدلوئ"), ("", "Not on a weak contrast", "پر نږدې رنګ یې مه ږدئ"),
     ("filter:drop-shadow(10px 12px 6px #0008)", "No shadow or glow", "سیوری مه ورکوئ"), (None, "Do not retype", "نوم یې په بله لیکبڼه مه لیکئ"), ("opacity:.35", "Do not fade", "مه یې تتوئ"), (f"outline:6px solid {G};outline-offset:-20px;border-radius:30px", "No frames", "چوکاټ مه ورکوئ")]
b = ""
for i, (c, e, p) in enumerate(X):
    x, y = 96 + (i % 4) * 440, 208 + (i // 4) * 392
    inner = L("horizontal-color", f"width:330px;{c}") if c is not None else L("mark-color", "height:120px") + f'<span style="font:italic 400 48px Georgia,serif;margin-left:8px">BunyanCode</span>'
    b += at(f"left:{x}px;top:{y}px;width:408px;height:264px;background:{'#7CC2A6' if i == 3 else '#fff'};display:flex;align-items:center;justify-content:center;overflow:hidden", inner) + at(f"left:{x}px;top:{y + 274}px;width:408px", f'<div style="font:700 26px Sora">{e}</div><div class="ps two" style="font-weight:700;font-size:26px;direction:ltr">{p}</div>')
page("paper", b, "Logo misuse", "د لوګو ناسم کارول")
# 16 stationery (the card without its bleed)
card = lambda n, x, y: at(f"left:{x}px;top:{y}px;width:680px;height:440px;overflow:hidden", f'<img src="../assets/{n}.png" style="position:absolute;width:728px;left:-24px;top:-24px">')
b = card("card-front", 96, 96) + card("card-back", 96, 560) + img("brand/assets/letterhead.png", "left:872px;top:96px;height:904px")
b += at("left:1572px;top:96px;width:280px", f'<div class="h1" style="font-size:44px">Stationery</div><div class="ps ac" style="font-weight:900;font-size:40px;text-align:left;direction:ltr">دفتري پاڼې</div>') + at("left:1572px;top:760px;width:290px", '<div class="h3">Card</div><p>85 × 55 mm, with 3 mm bleed</p><div class="h3" style="margin-top:26px">Letterhead</div><p>A4</p>')
page("paper", b, num=False); pages[-1] = pages[-1].replace("--g:#F4F7F6", f"--g:{MIST}")
# 17 social
P = "social/png/"
b = img(P + "facebook-cover.png", "left:96px;top:208px;width:1000px") + at(f"left:120px;top:476px;width:160px;height:160px;border-radius:50%;border:8px solid {MIST};overflow:hidden", '<img src="../../social/png/profile-navy.png" style="width:100%">')
b += img(P + "instagram-post-services.png", "left:1136px;top:208px;width:380px") + img(P + "instagram-post-intro.png", "left:1136px;top:608px;width:380px") + img(P + "instagram-story-services.png", "left:1556px;top:208px;width:268px") + img(P + "carousel-06-ai.png", "left:1556px;top:704px;width:227px;height:284px")
b += at("left:96px;top:672px;width:1000px", '<div class="h3">One name everywhere: @BunyanCodes</div><p style="margin-top:8px">The flat mark is the profile picture. Covers carry the slogan and one scene. In a feed, change the ground from post to post.</p><div class="pp" style="margin-top:12px">د پروفایل انځور ساده نښه ده. په پوښ کې شعار او یوه صحنه وي. د هر پوسټ شالید دې له مخکني پوسټ سره توپیر ولري.</div>')
page("paper", b, "Social media", "ټولنیزې شبکې"); pages[-1] = pages[-1].replace("--g:#F4F7F6", f"--g:{MIST}")
# 18 web
b = at("left:96px;top:208px;width:1330px;height:796px;background:#fff;border:2px solid #0A4957", "") + img(P + "website-hero.png", "left:98px;top:254px;width:1326px") + at("left:98px;top:210px;width:1326px;height:44px;background:#D7E1DE;color:#013543;font:600 21px/44px Sora;padding-left:26px", "bunyan.codes")
for i, n in enumerate(("dark", "light", "green")): b += at(f"left:{1536 + (i % 2) * 0}px;top:{208 + i * 262}px", L(f"appicon-{n}", "width:224px;display:block" + (";outline:0" if n != "dark" else "")))
page("navy", b, "Web and app", "وېب او اپلېکېشن", num=False)
# 19 back
page("navy", block("markdark", 960, 640, 470) + at("left:0;right:0;top:700px;text-align:center;font:900 76px/1.3 Vaz;direction:rtl", S) + at("left:0;right:0;top:846px;text-align:center;font:600 34px Sora;color:#0FE8B3", "bunyan.codes &nbsp; &nbsp; BunyanCodes@gmail.com &nbsp; &nbsp; @BunyanCodes"), num=False)

(B / "brand" / "guidelines" / "index.html").write_text(f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><title>BunyanCode brand guidelines</title><style>{CSS}</style></head><body>\n' + "\n".join(pages) + "\n</body></html>\n", encoding="utf-8")
print(len(pages), "pages")
