"""BunyanCode launch carousel (11 slides, 1080x1350, rendered @2x) + launch banners.
3D visuals: Higgsfield (launch/images). Layout, type, logo, icons: HTML/CSS here, rendered by render.js (Chromium).
python3 work/build.py && node work/render.js"""
import pathlib, sys, html
R = pathlib.Path(__file__).resolve().parent.parent          # launch/
B = R.parent                                                 # bunyancode/
sys.path.insert(0, str(B / "work"))
from social import ICON                                      # brand service icons (64-grid strokes)
OUT = R / "work" / "html"; OUT.mkdir(parents=True, exist_ok=True)

IMG = lambda n: (R / "images" / f"{n}.jpg").as_uri()
LOGO = lambda n: (B / "logo" / f"bunyancode-{n}.svg").as_uri()
FONT = lambda n: (B / "brand" / "fonts" / n).as_uri()
AMIRI = (B.parent / "fonts" / "google" / "Amiri-Bold.ttf").as_uri()
SITE, MAIL, HANDLE = "bunyan.codes", "BunyanCodes@gmail.com", "@BunyanCodes"
TOTAL = 11

SERVICES = [
 dict(k="software", en="Software Development", ps="سافټویر جوړونه",
  d="ستاسو د کاروبار له اړتیا سره سم دودیز سافټویر — له طرحې او ډیزاین نه تر وروستي تحویلۍ.",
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
# per-image vertical offset (px at 1080 width) so the object sits in the top band
SHIFT = dict(software=-190, web=-200, mobile=-190, network=-215, security=-195, ai=-170, cloud=-200, support=-200)

EXTRA = {'mail': '<rect x="6" y="14" width="52" height="36" rx="5"/><path d="M8 18l24 17 24-17"/>'}
NETS = __import__("json").loads((B / "work" / "networks.json").read_text())   # Font Awesome Free, CC BY 4.0
def nets(size, color="#0FE8B3"):
    """the network icons in a row: Facebook, Instagram, X, LinkedIn, YouTube, TikTok"""
    one = lambda n: (f'<svg width="{size}" height="{size}" viewBox="{(n["w"] - 512) / 2} 0 512 512" style="flex:none">'
                     f'<path d="{n["d"]}" fill="{color}"/></svg>')
    return ('<span style="display:flex;gap:10px;direction:ltr">'
            + "".join(one(NETS[k]) for k in ("facebook", "instagram", "x", "linkedin", "youtube", "tiktok")) + '</span>')

def icon(k, size, color="#0FE8B3", sw=3.2):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 64 64" fill="none" stroke="{color}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round">{(ICON | EXTRA)[k]}</svg>')

CSS = f"""
@font-face{{font-family:Vaz;src:url('{FONT("Vazirmatn[wght].ttf")}') format('truetype');font-weight:100 900}}
@font-face{{font-family:Sora;src:url('{FONT("Sora[wght].ttf")}') format('truetype');font-weight:100 900}}
@font-face{{font-family:Man;src:url('{FONT("Manrope[wght].ttf")}') format('truetype');font-weight:200 800}}
@font-face{{font-family:Mono;src:url('{FONT("JetBrainsMono[wght].ttf")}') format('truetype');font-weight:100 800}}
@font-face{{font-family:Amiri;src:url('{AMIRI}')}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{background:#021B23}}
.s{{position:relative;width:var(--w,1080px);height:var(--h,1350px);overflow:hidden;background:#021B23;color:#fff;font-family:Vaz}}
.abs{{position:absolute}}
.bg{{position:absolute;left:0;width:100%;display:block}}
.mono{{font-family:Mono;font-weight:600;letter-spacing:.18em;text-transform:uppercase}}
.ps{{font-family:Vaz;direction:rtl}}
.en{{font-family:Sora;direction:ltr}}
.hdr{{position:absolute;top:64px;left:76px;right:76px;height:60px;display:flex;align-items:center;justify-content:space-between;z-index:5}}
.hdr img{{height:52px}}
.cnt{{font-family:Mono;font-weight:700;font-size:21px;letter-spacing:.2em;color:#0FE8B3}}
.cnt b{{color:#fff}}
.ftr{{position:absolute;left:0;right:0;bottom:0;height:120px;z-index:5}}
.rail{{position:absolute;left:0;right:0;top:34px;height:2px;background:linear-gradient(90deg,rgba(15,232,179,.0),rgba(15,232,179,.45) 12%,rgba(15,232,179,.45) 88%,rgba(15,232,179,0))}}
.dots{{position:absolute;top:27px;left:50%;transform:translateX(-50%);display:flex;gap:8px;padding:0 14px;background:#021B23}}
.dots i{{display:block;width:22px;height:16px;background:#0D4A55;clip-path:polygon(4px 0,calc(100% - 4px) 0,100% 4px,100% calc(100% - 4px),calc(100% - 4px) 100%,4px 100%,0 calc(100% - 4px),0 4px)}}
.dots i.on{{width:48px;background:#0FE8B3}}
.dots i.done{{background:#00A865}}
.site{{position:absolute;left:76px;top:68px;font-family:Mono;font-weight:600;font-size:21px;letter-spacing:.14em;color:#8FB9BD}}
.nxt{{position:absolute;right:76px;top:62px;display:flex;align-items:center;gap:14px;direction:rtl}}
.nxt .p{{font-family:Vaz;font-weight:600;font-size:23px;color:#CFE6E6}}
.nxt .a{{width:40px;height:40px;border-radius:50%;background:#0FE8B3;display:grid;place-items:center}}
.brick{{display:inline-block;width:22px;height:12px;background:#0FE8B3;clip-path:polygon(3px 0,calc(100% - 3px) 0,100% 3px,100% calc(100% - 3px),calc(100% - 3px) 100%,3px 100%,0 calc(100% - 3px),0 3px)}}
.chf{{clip-path:polygon(var(--c) 0,calc(100% - var(--c)) 0,100% var(--c),100% calc(100% - var(--c)),calc(100% - var(--c)) 100%,var(--c) 100%,0 calc(100% - var(--c)),0 var(--c))}}
"""
ARROW = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#012C38" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'

def page(name, body, w=1080, h=1350):
    (OUT / f"{name}.html").write_text(
        f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head>'
        f'<body><div class="s" style="--w:{w}px;--h:{h}px">{body}</div></body></html>')
    print(name)

def header(n, logo=True):
    lg = f'<img src="{LOGO("horizontal-nodesc-ondark")}">' if logo else "<span></span>"
    return (f'<div class="hdr">{lg}'
            f'<div class="cnt"><b>{n:02d}</b> / {TOTAL:02d}</div></div>')

def footer(n, nxt="بل مخ"):
    dots = "".join(f'<i class="{"on" if i == n else "done" if i < n else ""}"></i>' for i in range(1, TOTAL + 1))
    right = (f'<div class="nxt"><span class="a">{ARROW}</span><span class="p">{nxt}</span></div>' if n < TOTAL else
             f'<div class="nxt"><span class="p" style="color:#0FE8B3">له تاسو مننه</span></div>')
    return f'<div class="ftr"><div class="rail"></div><div class="dots">{dots}</div><div class="site">{SITE}</div>{right}</div>'

# ---------------------------------------------------------------- 01 launch
def launch():
    b = f'<img class="bg" src="{IMG("launch-gate")}" style="top:-95px">'
    b += ('<div class="abs" style="inset:0;background:linear-gradient(180deg,rgba(2,20,27,.82) 0,rgba(2,20,27,.0) 230px),'
          'linear-gradient(0deg,#021B23 0,#021B23 420px,rgba(2,27,35,.9) 560px,rgba(2,27,35,0) 760px)"></div>')
    b += '<div class="abs" style="left:290px;top:270px;width:500px;height:500px;background:radial-gradient(closest-side,rgba(15,232,179,.38),rgba(15,232,179,.12) 55%,rgba(15,232,179,0))"></div>'
    b += header(1)
    b += ('<div class="abs ps" style="top:150px;left:0;right:0;text-align:center;font-family:Amiri;font-size:40px;color:#CFF7EA;'
          'text-shadow:0 0 18px rgba(15,232,179,.35)">بِسْمِ اللّٰهِ الرَّحْمٰنِ الرَّحِيْمِ</div>')
    # the real mark, glowing inside the open doors
    b += (f'<img class="abs" src="{LOGO("mark-ondark")}" style="left:50%;top:395px;height:240px;transform:translateX(-50%);'
          'filter:drop-shadow(0 0 30px rgba(15,232,179,.55)) drop-shadow(0 18px 30px rgba(0,0,0,.55))">')
    b += ('<div class="abs" style="left:0;right:0;top:800px;text-align:center">'
          '<div class="mono" style="font-size:22px;color:#0FE8B3;display:inline-flex;align-items:center;gap:16px">'
          '<span class="brick"></span>GRAND OPENING<span class="brick"></span></div>'
          '<div class="ps" style="font-weight:900;font-size:96px;line-height:1.12;margin-top:22px;letter-spacing:-.5px">'
          'د بنیان کوډ دروازې<br><span style="color:#0FE8B3">پرانیستل شوې!</span></div>'
          '<div class="en" style="font-weight:600;font-size:31px;color:#CFE6E6;margin-top:22px;letter-spacing:-.3px">'
          'BunyanCode is officially open.</div>'
          '<div class="ps" style="font-weight:500;font-size:27px;color:#8FB9BD;margin-top:12px">'
          'محکم بنیاد، هوسا سبا — ستاسو د ډیجیټل راتلونکي لپاره</div></div>')
    # swipe call-to-action
    b += ('<div class="ftr"><div class="rail"></div></div>'
          '<div class="abs" style="left:50%;bottom:52px;transform:translateX(-50%);display:flex;align-items:center;gap:18px;'
          'padding:12px 14px 12px 30px;border-radius:40px;background:rgba(15,232,179,.10);border:1.5px solid rgba(15,232,179,.55);'
          'backdrop-filter:blur(6px);direction:rtl;z-index:6">'
          '<span class="ps" style="font-weight:700;font-size:26px">زموږ خدمتونه وګورئ</span>'
          '<span class="mono" style="font-size:17px;color:#0FE8B3;letter-spacing:.16em">SWIPE</span>'
          f'<span style="width:48px;height:48px;border-radius:50%;background:#0FE8B3;display:grid;place-items:center">{ARROW}</span></div>')
    b += f'<div class="abs site" style="top:auto;bottom:66px;font-size:19px">{SITE}</div>'
    page("01-launch", b)

# ---------------------------------------------------------------- 02 overview
def overview():
    b = f'<img class="bg" src="{IMG("wall")}" style="top:0;opacity:.55">'
    b += '<div class="abs" style="inset:0;background:radial-gradient(120% 70% at 50% 0%,rgba(2,27,35,.2),#021B23 75%)"></div>'
    b += header(2)
    b += ('<div class="abs" style="top:170px;left:84px;right:84px;text-align:right">'
          '<div class="mono" style="font-size:21px;color:#0FE8B3;direction:ltr">WHAT WE DO · 08 SERVICES</div>'
          '<div class="ps" style="font-weight:900;font-size:92px;line-height:1.15;margin-top:10px">زموږ <span style="color:#0FE8B3">خدمتونه</span></div>'
          '<div class="ps" style="font-weight:500;font-size:28px;color:#B9D3D6;line-height:1.6;margin-top:6px">'
          'له یوه وړوکي وېب‌سایټ نه تر بشپړې تخنیکي زیربنا —<br>ټول تخنیکي خدمتونه په یوه ځای کې.</div></div>')
    cw, ch, gx, gy, x0, y0 = 444, 160, 24, 20, 84, 480
    for i, s in enumerate(SERVICES):
        col, row = 1 - i % 2, i // 2              # RTL reading order: first card top-right
        x, y = x0 + col * (cw + gx), y0 + row * (ch + gy)
        b += (f'<div class="abs chf" style="--c:16px;left:{x}px;top:{y}px;width:{cw}px;height:{ch}px;background:rgba(15,232,179,.32)">'
              f'<div class="abs chf" style="--c:15px;inset:1.5px;background:linear-gradient(135deg,#06323C,#03222B)"></div>'
              f'<img class="abs chf" src="{IMG(s["k"])}" style="--c:12px;right:16px;top:16px;width:128px;height:128px;object-fit:cover">'
              f'<div class="abs" style="right:166px;left:18px;top:26px;text-align:right">'
              f'<div class="ps" style="font-weight:800;font-size:{30 if len(s["ps"]) < 18 else 26}px;line-height:1.3">{s["ps"]}</div>'
              f'<div class="en" style="font-weight:600;font-size:{19 if len(s["en"]) < 20 else 17}px;color:#7FE9CB;margin-top:6px">{html.escape(s["en"])}</div></div>'
              f'<div class="abs" style="left:22px;bottom:20px;display:flex;align-items:center;gap:10px">{icon(s["k"], 34)}'
              f'<span class="mono" style="font-size:16px;color:#5F9AA0">{i+1:02d}</span></div></div>')
    b += footer(2, "تفصیل ته")
    page("02-services", b)

# ---------------------------------------------------------------- 03..10 services
def service(i, s):
    n = i + 3
    b = f'<img class="bg" src="{IMG(s["k"])}" style="top:{SHIFT[s["k"]]}px">'
    b += ('<div class="abs" style="inset:0;background:linear-gradient(180deg,rgba(2,20,27,.85) 0,rgba(2,20,27,0) 220px),'
          'linear-gradient(0deg,#021B23 0,#021B23 640px,rgba(2,27,35,.88) 760px,rgba(2,27,35,0) 930px)"></div>')
    b += header(n)
    # stack chips floating over the image bottom
    chips = "".join(f'<span class="mono" style="font-size:16px;letter-spacing:.08em;text-transform:none;padding:9px 16px;'
                    f'border-radius:22px;background:rgba(2,27,35,.7);border:1.3px solid rgba(15,232,179,.4);color:#BFF5E5">{html.escape(t)}</span>'
                    for t in s["s"])
    b += f'<div class="abs" style="left:84px;right:84px;top:548px;display:flex;flex-wrap:wrap;gap:10px;direction:ltr">{chips}</div>'
    b += (f'<div class="abs" style="top:625px;left:84px;right:84px;text-align:right">'
          f'<div style="display:flex;justify-content:space-between;align-items:center;direction:ltr">'
          f'<span class="mono" style="font-size:20px;color:#0FE8B3">SERVICE {i+1:02d} / 08</span>'
          f'<span style="display:flex;gap:6px">' + "".join(f'<span class="brick" style="width:18px;height:10px;background:{"#0FE8B3" if j == i else "#0D4A55"}"></span>' for j in range(8)) + '</span></div>'
          f'<div class="ps" style="font-weight:900;font-size:{84 if len(s["ps"]) < 16 else 72}px;line-height:1.2;margin-top:18px">{s["ps"]}</div>'
          f'<div class="en" style="font-weight:700;font-size:32px;color:#7FE9CB;margin-top:2px;letter-spacing:-.4px">{html.escape(s["en"])}</div>'
          f'<div class="ps" style="font-weight:500;font-size:27px;color:#B9D3D6;line-height:1.65;margin-top:18px;text-wrap:balance">{s["d"]}</div>'
          f'<div style="height:1.5px;margin:26px 0 18px;background:linear-gradient(270deg,rgba(15,232,179,.55),rgba(15,232,179,0))"></div>')
    for t in s["b"]:
        b += (f'<div class="ps" style="display:flex;align-items:center;gap:18px;font-weight:600;font-size:27px;line-height:1.85;color:#EAF5F4">'
              f'<span class="brick" style="flex:none"></span><span>{t}</span></div>')
    b += '</div>'
    b += footer(n)
    page(f"{n:02d}-{s['k']}", b)

# ---------------------------------------------------------------- 11 contact
def contact():
    b = f'<img class="bg" src="{IMG("launch-gate")}" style="top:-40px;opacity:.5;filter:blur(2px)">'
    b += '<div class="abs" style="inset:0;background:radial-gradient(90% 60% at 50% 38%,rgba(2,27,35,.35),#021B23 80%)"></div>'
    b += header(11)
    b += (f'<img class="abs" src="{LOGO("mark-ondark")}" style="left:50%;top:230px;height:230px;transform:translateX(-50%);'
          'filter:drop-shadow(0 0 34px rgba(15,232,179,.5))">')
    b += ('<div class="abs" style="left:84px;right:84px;top:540px;text-align:center">'
          '<div class="mono" style="font-size:21px;color:#0FE8B3">LET’S BUILD TOGETHER</div>'
          '<div class="ps" style="font-weight:900;font-size:84px;line-height:1.2;margin-top:16px">راځئ، ستاسو پروژه<br><span style="color:#0FE8B3">پیل کړو</span></div>'
          '<div class="ps" style="font-weight:500;font-size:28px;color:#B9D3D6;line-height:1.6;margin-top:16px">'
          'خپله اړتیا راسره شریکه کړئ — وړیا مشوره او د پروژې ارزونه درته وړاندې کوو.</div></div>')
    rows = [("web", SITE, "وېب‌سایټ"), ("mail", MAIL, "برېښنالیک"), ("nets", HANDLE, "ټولنیزې شبکې")]
    y = 880
    for k, v, lab in rows:
        lead = nets(30) if k == "nets" else icon(k, 40)
        b += (f'<div class="abs chf" style="--c:14px;left:150px;right:150px;top:{y}px;height:88px;background:rgba(15,232,179,.35)">'
              f'<div class="abs chf" style="--c:13px;inset:1.5px;background:#05303A;display:flex;align-items:center;justify-content:space-between;padding:0 30px">'
              f'<span style="display:flex;align-items:center;gap:18px">{lead}<span class="en" style="font-weight:600;font-size:{27 if k == "nets" else 31}px">{v}</span></span>'
              f'<span class="ps" style="font-weight:600;font-size:24px;color:#8FB9BD">{lab}</span></div></div>')
        y += 104
    b += ('<div class="abs ps" style="left:0;right:0;top:1196px;text-align:center;font-weight:600;font-size:25px;color:#CFE6E6">'
          'موږ فالو کړئ او زموږ د پرانیستنې خبر له نورو سره شریک کړئ</div>')
    b += footer(11)
    page("11-contact", b)

# ---------------------------------------------------------------- launch banners (wide + story)
def launch_wide():
    W, H = 1920, 1080
    b = f'<img class="bg" src="{IMG("launch-gate-wide")}" style="top:0;height:100%;object-fit:cover">'
    b += '<div class="abs" style="inset:0;background:linear-gradient(90deg,#021B23 0,rgba(2,27,35,.96) 50%,rgba(2,27,35,0) 66%),linear-gradient(0deg,rgba(2,27,35,.9) 0,rgba(2,27,35,0) 260px)"></div>'
    b += '<div class="abs" style="left:1166px;top:285px;width:500px;height:500px;background:radial-gradient(closest-side,rgba(15,232,179,.35),rgba(15,232,179,0))"></div>'
    b += f'<img class="abs" src="{LOGO("horizontal-nodesc-ondark")}" style="left:120px;top:96px;height:70px">'
    b += f'<img class="abs" src="{LOGO("mark-ondark")}" style="left:1322px;top:420px;height:230px;filter:drop-shadow(0 0 30px rgba(15,232,179,.55))">'
    b += ('<div class="abs" style="left:120px;width:980px;top:300px;text-align:right">'
          '<div class="ps" style="font-family:Amiri;font-size:36px;color:#CFF7EA">بِسْمِ اللّٰهِ الرَّحْمٰنِ الرَّحِيْمِ</div>'
          '<div class="mono" style="font-size:22px;color:#0FE8B3;margin-top:28px;direction:ltr">GRAND OPENING</div>'
          '<div class="ps" style="font-weight:900;font-size:104px;line-height:1.12;margin-top:10px">د بنیان کوډ دروازې<br><span style="color:#0FE8B3">پرانیستل شوې!</span></div>'
          '<div class="en" style="font-weight:600;font-size:34px;color:#CFE6E6;margin-top:24px">BunyanCode is officially open.</div>'
          '<div class="ps" style="font-weight:500;font-size:30px;color:#8FB9BD;margin-top:12px">محکم بنیاد، هوسا سبا — ستاسو د ډیجیټل راتلونکي لپاره</div></div>')
    b += (f'<div class="abs mono" style="left:120px;bottom:80px;font-size:24px;color:#8FB9BD;text-transform:none">{SITE}</div>'
          '<div class="abs mono" style="left:430px;bottom:80px;font-size:18px;color:#5F9AA0;letter-spacing:.2em">SOFTWARE · WEB · MOBILE · NETWORK · SECURITY · AI · CLOUD · IT SUPPORT</div>')
    page("launch-banner-1920x1080", b, W, H)

def launch_story():
    W, H = 1080, 1920
    b = f'<img class="bg" src="{IMG("launch-gate-tall")}" style="top:0;height:100%;object-fit:cover">'
    b += ('<div class="abs" style="inset:0;background:linear-gradient(180deg,rgba(2,20,27,.85) 0,rgba(2,20,27,0) 320px),'
          'linear-gradient(0deg,#021B23 0,#021B23 560px,rgba(2,27,35,.88) 650px,rgba(2,27,35,0) 780px)"></div>')
    b += '<div class="abs" style="left:290px;top:700px;width:500px;height:500px;background:radial-gradient(closest-side,rgba(15,232,179,.35),rgba(15,232,179,0))"></div>'
    b += f'<img class="abs" src="{LOGO("horizontal-nodesc-ondark")}" style="left:50%;transform:translateX(-50%);top:130px;height:66px">'
    b += ('<div class="abs ps" style="top:250px;left:0;right:0;text-align:center;font-family:Amiri;font-size:40px;color:#CFF7EA">'
          'بِسْمِ اللّٰهِ الرَّحْمٰنِ الرَّحِيْمِ</div>')
    b += f'<img class="abs" src="{LOGO("mark-ondark")}" style="left:50%;top:822px;height:250px;transform:translateX(-50%);filter:drop-shadow(0 0 30px rgba(15,232,179,.55))">'
    b += ('<div class="abs" style="left:0;right:0;top:1240px;text-align:center">'
          '<div class="mono" style="font-size:24px;color:#0FE8B3">GRAND OPENING</div>'
          '<div class="ps" style="font-weight:900;font-size:100px;line-height:1.12;margin-top:18px">د بنیان کوډ دروازې<br><span style="color:#0FE8B3">پرانیستل شوې!</span></div>'
          '<div class="en" style="font-weight:600;font-size:33px;color:#CFE6E6;margin-top:24px">BunyanCode is officially open.</div>'
          '<div class="ps" style="font-weight:500;font-size:29px;color:#8FB9BD;margin-top:12px">محکم بنیاد، هوسا سبا</div>'
          f'<div class="mono" style="font-size:28px;color:#0FE8B3;margin-top:60px;text-transform:none">{SITE}</div></div>')
    page("launch-story-1080x1920", b, W, H)

if __name__ == "__main__":
    launch(); overview()
    for i, s in enumerate(SERVICES): service(i, s)
    contact()
    if (R / "images" / "launch-gate-wide.jpg").exists(): launch_wide()
    if (R / "images" / "launch-gate-tall.jpg").exists(): launch_story()
