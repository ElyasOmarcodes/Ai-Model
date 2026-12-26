"""BunyanCode launch set: 11 slides (1080x1350), wide banner, story and two A3 posters.
The pictures are the 3D blocks of ../blocks (made by code: work/blocks.py, then work/pack.py).
python3 work/build.py && node work/render.js 2"""
import html, json, pathlib, sys
R = pathlib.Path(__file__).resolve().parent.parent          # launch/
B = R.parent                                                 # bunyancode/
sys.path.insert(0, str(B / "work"))
from theme import GROUND, SLOGAN, THEME, place
OUT = R / "work" / "html"; OUT.mkdir(parents=True, exist_ok=True)

LOGO = lambda n: (B / "logo" / f"bunyancode-{n}.svg").as_uri()
FONT = lambda n: (B / "brand" / "fonts" / n).as_uri()
NETS = json.loads((B / "work" / "networks.json").read_text())   # Font Awesome Free, CC BY 4.0
SITE, MAIL, HANDLE = "bunyan.codes", "BunyanCodes@gmail.com", "@BunyanCodes"
TOTAL = 11

SERVICES = [
 dict(k="software", en="Software Development", ps="سافټویر جوړونه",
  d="ستاسو د کاروبار له اړتیا سره سم دودیز سافټویر، له طرحې او ډیزاین نه تر وروستي تحویلۍ.",
  b=["دودیز سافټویر او د کاروبار سیستمونه (ERP، CRM)", "د ډیټابیس ډیزاین او مدیریت", "د API جوړونه او د سیستمونو نښلول",
     "ډېسکټاپ او د ادارو اپلېکېشنونه", "ازموینه، تحویلي او دوامداره ملاتړ"],
  s=["Python", ".NET", "Java", "Node.js", "PostgreSQL"]),
 dict(k="web", en="Web Development", ps="وېب‌سایټ جوړونه",
  d="چټک، ښکلي او خوندي وېب‌سایټونه چې په هره وسیله ښه ښکاري او ستاسو پیرودونکي زیاتوي.",
  b=["شرکتي او شخصي وېب‌سایټونه", "آنلاین پلورنځي (E‑commerce)", "وېب اپلېکېشنونه او ډشبورډونه",
     "په ټولو وسیلو برابر ډیزاین (Responsive) او SEO", "هوسټنګ، ډومېن او منظمه ساتنه"],
  s=["React", "Next.js", "Laravel", "WordPress", "Tailwind"]),
 dict(k="mobile", en="Mobile App Development", ps="موبایل اپلېکېشن جوړونه",
  d="د Android او iOS لپاره اسانه، چټک او ښکلي اپلېکېشنونه چې ستاسو خدمت د خلکو جیب ته رسوي.",
  b=["Android او iOS اپلېکېشنونه", "یو کوډ، دوه پلاټفورمه (Flutter، React Native)", "د کارن تجربې او انټرفېس ډیزاین (UI/UX)",
     "د آنلاین تادیاتو او خبرتیاوو نښلول", "Play Store او App Store ته خپرول"],
  s=["Kotlin", "Swift", "Flutter", "React Native", "Firebase"]),
 dict(k="network", en="Network Solutions", ps="د شبکو حللارې",
  d="د دفترونو او ادارو لپاره پیاوړې، چټکې او منظمې شبکې — له ډیزاین نه تر نصب او څارنې.",
  b=["د LAN او WAN شبکو ډیزاین او نصب", "Wi‑Fi او د کېبلونو منظم نصب (Structured Cabling)", "د روټر، سویچ او فایروال تنظیم",
     "VPN او د څانګو یو له بل سره نښلول", "د شبکې څارنه او د ستونزو هوارول"],
  s=["Cisco", "MikroTik", "Ubiquiti", "Fortinet"]),
 dict(k="security", en="Cybersecurity", ps="سایبري امنیت",
  d="ستاسو معلومات، سیستمونه او اعتبار د سایبري ګواښونو پر وړاندې خوندي ساتو.",
  b=["امنیتي ارزونه او د کمزوریو موندنه", "د نفوذ ازموینه (Penetration Testing)", "فایروال، انټي‌ویروس او د لاسرسي کنټرول",
     "د معلوماتو بیک‌اپ او بېرته راګرځول", "د کارکوونکو امنیتي پوهاوی او روزنه"],
  s=["OWASP", "ISO 27001", "SIEM", "Zero Trust"]),
 dict(k="ai", en="Artificial Intelligence", ps="مصنوعي ځیرکتیا",
  d="هوښیار حلونه چې کارونه اتومات کوي، معلومات تحلیلوي او ښې پرېکړې اسانه کوي.",
  b=["چټ‌بوټونه او هوښیار مرستیالان", "د ورځنیو کارونو اتومات کول (Automation)", "د معلوماتو تحلیل او وړاندوینه",
     "د انځور، غږ او متن پېژندنه", "ستاسو په سیستمونو کې د AI ځای پر ځای کول"],
  s=["Python", "LLMs", "Machine Learning", "Computer Vision"]),
 dict(k="cloud", en="Cloud & Infrastructure", ps="کلاوډ او تخنیکي زیربنا",
  d="باوري، د پراختیا وړ او خوندي زیربنا چې ستاسو سیستمونه هر وخت چالان ساتي.",
  b=["کلاوډ ته د سیستمونو لېږد (Cloud Migration)", "سرورونه، هوسټنګ او ورچوالیزیشن", "DevOps او اتومات CI/CD",
     "بیک‌اپ او د ناورین وروسته بیا رغونه", "د لګښت او فعالیت ښه کول"],
  s=["AWS", "Azure", "Docker", "Kubernetes", "Linux"]),
 dict(k="support", en="IT Support", ps="تخنیکي ملاتړ",
  d="کله چې اړتیا وي، موږ درسره یو — چټک، باوري او مسلکي تخنیکي ملاتړ.",
  b=["د کمپیوټرونو او وسایلو ترمیم او ساتنه", "لېرې (Remote) او حضوري مرسته", "د سافټویرونو نصب او تنظیم",
     "د ادارو لپاره میاشتني ملاتړ تړونونه", "د کارکوونکو تخنیکي روزنه"],
  s=["Helpdesk", "Remote", "On‑site", "SLA"]),
]

CSS = f"""
@font-face{{font-family:Vaz;src:url('{FONT("Vazirmatn[wght].ttf")}') format('truetype');font-weight:100 900}}
@font-face{{font-family:Sora;src:url('{FONT("Sora[wght].ttf")}') format('truetype');font-weight:100 900}}
@font-face{{font-family:Man;src:url('{FONT("Manrope[wght].ttf")}') format('truetype');font-weight:200 800}}
@font-face{{font-family:Mono;src:url('{FONT("JetBrainsMono[wght].ttf")}') format('truetype');font-weight:100 800}}
*{{box-sizing:border-box;margin:0;padding:0}}
.s{{position:relative;width:var(--w,1080px);height:var(--h,1350px);overflow:hidden;background:var(--g);color:var(--i);font-family:Vaz}}
.abs{{position:absolute}}
.mono{{font-family:Mono;font-weight:700;letter-spacing:.04em}}
.ps{{font-family:Vaz;direction:rtl}}
.en{{font-family:Sora;direction:ltr;letter-spacing:-.02em}}
.t{{font-weight:900;line-height:1.24;letter-spacing:-.01em}}
.cut{{clip-path:polygon(var(--c) 0,calc(100% - var(--c)) 0,100% var(--c),100% calc(100% - var(--c)),calc(100% - var(--c)) 100%,var(--c) 100%,0 calc(100% - var(--c)),0 var(--c))}}
.two{{color:var(--e)}} .ac{{color:var(--a)}}
.li{{display:flex;align-items:center;gap:20px;font-weight:600;direction:rtl}}
.li i{{flex:none;width:26px;height:16px;background:var(--a);--c:4px}}
"""


def page(name, theme, body, w=1080, h=1350):
    g, i, e, a, *_ = THEME[theme]
    (OUT / f"{name}.html").write_text(
        f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="s" '
        f'style="--w:{w}px;--h:{h}px;--g:{g};--i:{i};--e:{e};--a:{a}">{body}</div></body></html>', encoding="utf-8")
    print(name)


def block(name, cx, bottom, w):
    """a 3D scene: its solid part is w wide, its middle at cx and its foot at `bottom`"""
    x, y, W, _ = place(name, cx, bottom, w)
    return f'<img class="abs" src="{(B / "blocks" / f"{name}.webp").as_uri()}" style="width:{W:.1f}px;left:{x:.1f}px;top:{y:.1f}px">'


def nets(size, color, gap=.5):
    one = lambda n: f'<svg width="{size}" height="{size}" viewBox="{(n["w"] - 512) / 2} 0 512 512" style="flex:none"><path d="{n["d"]}" fill="{color}"/></svg>'
    return (f'<span style="display:inline-flex;gap:{size * gap:.0f}px;direction:ltr">' + "".join(one(NETS[k]) for k in ("facebook", "instagram", "x", "linkedin", "youtube", "tiktok")) + "</span>")


def arrow(size, color):
    return f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="square"><path d="M4 12h15M13 5.5l6.5 6.5-6.5 6.5"/></svg>'


def frame(n, theme, nxt="بل مخ", site=True):
    """logo and number above; the course of bricks below: one more is laid on every slide"""
    lg, on, off = THEME[theme][4], THEME[theme][5], THEME[theme][6]
    out = (f'<img class="abs" src="{LOGO(lg)}" style="left:70px;top:58px;height:62px">'
           f'<div class="abs mono" style="right:76px;top:74px;font-size:25px"><b>{n:02d}</b><span class="two"> / {TOTAL}</span></div>')
    bw = (1080 - 2 * 76 - 10 * 8) / 11
    out += "".join(f'<div class="abs cut" style="--c:6px;left:{76 + i * (bw + 8):.1f}px;top:1290px;width:{bw:.1f}px;height:24px;background:{on if i < n else off}"></div>' for i in range(TOTAL))
    if site: out += f'<div class="abs mono two" style="left:76px;top:1236px;font-size:22px">{SITE}</div>'
    if n < TOTAL: out += f'<div class="abs ps" style="right:76px;top:1226px;display:flex;align-items:center;gap:14px;direction:ltr;font-weight:700;font-size:26px">{nxt}{arrow(28, THEME[theme][1])}</div>'
    return out


def points(items, size, gap, cols=1):
    return (f'<div style="display:grid;grid-template-columns:repeat({cols},auto);justify-content:{"space-between" if cols > 1 else "start"};direction:rtl;gap:{gap}px 30px">'
            + "".join(f'<div class="li" style="font-size:{size}px;line-height:1.5"><i class="cut"></i><span>{t}</span></div>' for t in items) + "</div>")


def launch():
    b = block("launch", 520, 1208, 690) + frame(1, "green", "زموږ خدمتونه وګورئ")
    b += ('<div class="abs ps t" style="right:76px;left:76px;top:168px;font-size:112px">د بنیان کوډ دروازې<br>پرانیستل شوې!</div>'
          '<div class="abs en" style="left:76px;top:480px;font-weight:700;font-size:33px;line-height:1.35">BunyanCode<br>is officially open.</div>'
          f'<div class="abs ps cut" style="--c:14px;right:76px;top:478px;background:#013543;padding:14px 32px 18px;font-weight:800;font-size:44px">{" ".join(SLOGAN)}</div>')
    page("01-launch", "green", b)


def overview():
    b = block("city", 540, 725, 960) + frame(2, "paper", "تفصیل ته")
    b += '<div class="abs ps t" style="right:76px;top:752px;font-size:82px">زموږ <span class="ac">خدمتونه</span></div>'
    b += '<div class="abs mono ac" style="left:76px;top:806px;font-size:26px">8 SERVICES</div>'
    for i, s in enumerate(SERVICES):
        x, y = 76 + (1 - i % 2) * 476, 884 + (i // 2) * 84
        b += (f'<div class="abs" style="left:{x}px;top:{y}px;width:452px;height:76px;border-top:2px solid #CBD8D4;display:flex;align-items:center;justify-content:space-between;direction:rtl">'
              f'<span class="ps" style="font-weight:800;font-size:{31 if len(s["ps"]) < 20 else 28}px">{s["ps"]}</span><span class="mono ac" style="font-size:22px">{i + 1:02d}</span></div>')
    page("02-services", "paper", b)


def service(i, s):
    n, k = i + 3, s["k"]; th = GROUND[k]; card = THEME[th][7]
    stack = f'<span class="mono two" style="font-size:22px;font-weight:600;letter-spacing:0">{html.escape("  ·  ".join(s["s"]))}</span>'
    size = 100 if len(s["ps"]) < 16 else 84 if len(s["ps"]) < 22 else 78
    name = (f'<div class="ps t" style="font-size:{size}px">{s["ps"]}</div>'
            f'<div class="en ac" style="font-weight:700;font-size:38px;direction:rtl;margin-top:14px">{html.escape(s["en"])}</div>')
    if i % 2 == 0:                                            # picture above, words below
        b = block(k, 540, 690, WIDE[k]) + frame(n, th)
        b += (f'<div class="abs" style="left:76px;right:76px;top:706px">{name}'
              f'<div class="ps two" style="font-weight:500;font-size:30px;line-height:1.55;margin-top:12px;text-wrap:balance">{s["d"]}</div>'
              f'<div style="margin-top:20px">{points(s["b"][:4], 29, 5, 1)}</div></div>')
    else:                                                      # words above, picture in the middle, a card below
        b = block(k, 540, 914, WIDE[k]) + frame(n, th)
        b += (f'<div class="abs" style="left:76px;right:76px;top:160px">{name}</div>'
              f'<div class="abs cut" style="--c:26px;left:76px;right:76px;top:930px;height:282px;background:{card};padding:32px 40px">{points(s["b"][:4], 32, 7, 1)}</div>')
    page(f"{n:02d}-{k}", th, b)


WIDE = dict(software=700, web=630, mobile=560, network=700, security=640, ai=790, cloud=560, support=700)


def contact():
    b = block("markdark", 540, 690, 560) + frame(11, "navy", site=False)
    b += ('<div class="abs ps t" style="left:76px;right:76px;top:700px;font-size:92px;text-align:center">راځئ، ستاسو پروژه<br><span class="ac">پیل کړو</span></div>')
    rows = ((f'<span class="en">{SITE}</span>', "وېب‌سایټ"), (f'<span class="en">{MAIL}</span>', "برېښنالیک"), (f'<span style="display:flex;gap:22px;align-items:center;direction:ltr"><span class="en">{HANDLE}</span>{nets(27, "#0FE8B3")}</span>', "ټولنیزې شبکې"))
    for i, (v, lab) in enumerate(rows):
        b += (f'<div class="abs" style="left:76px;right:76px;top:{960 + i * 84}px;height:84px;border-top:2px solid #0F5161;display:flex;align-items:center;justify-content:space-between;font-weight:700;font-size:33px">'
              f'{v}<span class="ps two" style="font-weight:600;font-size:27px">{lab}</span></div>')
    b += '<div class="abs ps" style="left:0;right:0;text-align:center;top:1222px;font-weight:700;font-size:27px">موږ فالو کړئ</div>'
    page("11-contact", "navy", b)


def foot(y, w, size, color, pad):
    """the contacts in one line"""
    return (f'<div class="abs" style="left:{pad}px;right:{pad}px;top:{y}px;display:flex;justify-content:space-between;align-items:center;font-size:{size}px;font-weight:700;color:{color}">'
            f'<span class="en">{SITE}</span><span class="en">{MAIL}</span><span style="display:flex;gap:{size * .6:.0f}px;align-items:center">{nets(size, color)}<span class="en">{HANDLE}</span></span></div>')


def wide():
    W, H = 1920, 1080
    b = block("launch", 520, 1000, 900) + f'<img class="abs" src="{LOGO("horizontal-nodesc-white")}" style="right:112px;top:84px;height:84px">'
    b += ('<div class="abs ps t" style="right:120px;top:258px;font-size:124px">د بنیان کوډ دروازې<br>پرانیستل شوې!</div>'
          '<div class="abs en" style="right:120px;top:592px;font-weight:700;font-size:40px">BunyanCode is officially open.</div>'
          f'<div class="abs ps cut" style="--c:18px;right:120px;top:690px;background:#013543;padding:18px 42px 24px;font-weight:800;font-size:58px">{" ".join(SLOGAN)}</div>'
          f'<div class="abs" style="right:120px;top:922px;display:flex;gap:34px;align-items:center;font-size:30px;font-weight:700"><span class="en">{SITE}</span><span style="width:3px;height:30px;background:#0FE8B3"></span><span style="display:flex;gap:20px;align-items:center">{nets(28, "#fff")}<span class="en">{HANDLE}</span></span></div>')
    page("launch-banner-1920x1080", "green", b, W, H)


def story():
    W, H = 1080, 1920
    b = block("launch", 540, 1482, 800) + f'<img class="abs" src="{LOGO("horizontal-nodesc-white")}" style="right:70px;top:250px;height:78px">'
    b += ('<div class="abs ps t" style="right:76px;left:76px;top:372px;font-size:116px">د بنیان کوډ دروازې<br>پرانیستل شوې!</div>'
          '<div class="abs en" style="right:76px;top:684px;font-weight:700;font-size:36px">BunyanCode is officially open.</div>'
          f'<div class="abs ps cut" style="--c:18px;left:76px;right:76px;top:1520px;background:#013543;padding:16px 0 24px;text-align:center;font-weight:800;font-size:60px">{" ".join(SLOGAN)}</div>'
          f'<div class="abs" style="left:76px;right:76px;top:1668px;display:flex;justify-content:space-between;align-items:center;font-size:31px;font-weight:700"><span class="en">{SITE}</span><span style="display:flex;gap:18px;align-items:center">{nets(27, "#fff")}<span class="en">{HANDLE}</span></span></div>')
    page("launch-story-1080x1920", "green", b, W, H)


def posters():
    """A3 upright, 1240 x 1754 units"""
    W, H = 1240, 1754
    # 1: the slogan
    b = block("launch", 620, 1588, 850) + f'<img class="abs" src="{LOGO("horizontal-nodesc-white")}" style="left:84px;top:84px;height:86px">'
    b += (f'<div class="abs ps t" style="right:92px;top:214px;font-size:184px;line-height:1.2">{SLOGAN[0]}<br>{SLOGAN[1]}</div>'
          '<div class="abs en" style="right:92px;top:706px;font-weight:700;font-size:40px;line-height:1.35">A solid foundation, effortless management.</div>')
    b += '<div class="abs" style="left:0;right:0;bottom:0;height:124px;background:#013543"></div>' + foot(1676, W, 25, "#fff", 92)
    page("poster-slogan-A3", "green", b, W, H)
    # 2: the services
    b = block("city", 620, 1112, 1060) + f'<img class="abs" src="{LOGO("horizontal-nodesc-color")}" style="left:84px;top:84px;height:86px">'
    b += ('<div class="abs ps t" style="right:92px;top:196px;font-size:104px">ټول تخنیکي خدمتونه<br><span class="ac">پر یوه محکم بنیاد</span></div>')
    for i, s in enumerate(SERVICES):
        x, y = 92 + (1 - i % 2) * 544, 1132 + (i // 2) * 108
        b += (f'<div class="abs" style="left:{x}px;top:{y}px;width:512px;height:100px;border-top:3px solid #013543;padding-top:12px;direction:rtl">'
              f'<div class="ps" style="font-weight:800;font-size:33px;line-height:1.3">{s["ps"]}</div><div class="en two" style="font-weight:600;font-size:21px;direction:rtl">{html.escape(s["en"])}</div></div>')
    b += '<div class="abs" style="left:0;right:0;bottom:0;height:124px;background:#009458"></div>' + foot(1676, W, 25, "#fff", 92)
    page("poster-services-A3", "paper", b, W, H)


if __name__ == "__main__":
    launch(); overview()
    for i, s in enumerate(SERVICES): service(i, s)
    contact(); wide(); story(); posters()
