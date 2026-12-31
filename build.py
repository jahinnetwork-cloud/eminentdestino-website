import json, os, shutil, sys, zipfile, re

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src")
OUT = ROOT

SERVICES = json.load(open(f"{SRC}/services.json", encoding="utf-8"))
COUNTRIES = json.load(open(f"{SRC}/countries.json", encoding="utf-8"))
sys.path.insert(0, SRC)
import art
MCN_COPY = json.load(open(f"{SRC}/mcn-copy.json", encoding="utf-8"))
CSS = open(f"{SRC}/style.css", encoding="utf-8").read()
CSS += """
ol{margin:0;padding:0;list-style:none}
.sp-hero::after{background:var(--orange-tint)}
.sec--tint .forbox{background:#fff}
.sec--tint .form{background:#fff}
.sec--line{border-top:1px solid var(--line)}
"""
JS = open(f"{SRC}/site.js", encoding="utf-8").read().replace(
    "/*__SERVICES__*/[]", json.dumps(SERVICES + COUNTRIES, ensure_ascii=False)).replace(
    "/*__MCN_COPY__*/{}", json.dumps(MCN_COPY["my"], ensure_ascii=False))

ICONS = {
 "youtube-mcn": '<rect x="3" y="5" width="18" height="14" rx="4"/><path d="M10 9.5v5l4.5-2.5z"/>',
 "music-distribution": '<path d="M9 18V6l10-2v12"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="16.5" cy="16" r="2.5"/>',
 "music-publishing": '<path d="M5 4h10a3 3 0 0 1 3 3v13H8a3 3 0 0 1-3-3z"/><path d="M8 8h6M8 12h6"/>',
 "facebook": '<path d="M4 11v2a1 1 0 0 0 1 1h2l5 4V6L7 10H5a1 1 0 0 0-1 1z"/><path d="M16 9a4 4 0 0 1 0 6"/>',
 "white-label": '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/>',
 "api": '<path d="M8 8l-4 4 4 4M16 8l4 4-4 4M13.5 5l-3 14"/>',
 "copyright": '<path d="M12 3l8 3v6c0 4.5-3.2 7.8-8 9-4.8-1.2-8-4.5-8-9V6z"/><path d="M14.8 9.6a3.3 3.3 0 1 0 0 4.8"/>',
 "funding": '<circle cx="12" cy="12" r="8.5"/><path d="M12 6.5v11M9.2 9.4c.5-1 2.6-1.4 3.6-.5 1 .9.6 2-.9 2.4l-1.7.5c-1.5.4-1.9 1.5-.9 2.4 1 .9 3.2.6 3.7-.6"/>',
 "film-protection": '<rect x="3" y="8" width="18" height="12" rx="2"/><path d="M3 8l3-4h3L6 8M9 8l3-4h3l-3 4M15 8l3-4h3l-3 4"/><path d="M9.5 14l2 2 3.5-3.5"/>',
 "video-production": '<rect x="3" y="9" width="18" height="11" rx="2"/><path d="M3 9l3-5h4L7 9M10 9l3-5h4l-3 5M17 9l3-5"/>',
}
APP_LOGIN = "https://mm.eminentdestino.com/login"
APP_APPLY = "https://mm.eminentdestino.com/apply"
ARROW = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
CHECK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'
def svg(inner): return f'<svg viewBox="0 0 24 24" aria-hidden="true">{inner}</svg>'
def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;")
SVC = {s["id"]: s for s in SERVICES}

# ---------------------------------------------------------------- shared blocks
def header(home):
    idx = "" if home else "../index.html"
    brand = "#top" if home else "../index.html"
    nav = f'''
        <a href="{idx}#services" data-i18n="nav.services">Services</a>
        <a href="{idx}#mcn" data-i18n="nav.mcn">YouTube MCN</a>
        <a href="{idx}#partners" data-i18n="nav.partners">Partners &amp; API</a>
        <a href="{idx}#markets" data-i18n="nav.markets">Markets</a>
        <a href="#contact" data-i18n="nav.contact">Contact</a>'''
    return f'''
<header class="hdr">
  <div class="wrap">
    <div class="hdr__bar">
      <a class="logo" href="{brand}" aria-label="Eminent Destino">
        <img class="logo__img" alt="Eminent Destino" referrerpolicy="no-referrer" decoding="async">
        <span class="logo__fb"><b>EDO</b><em>Eminent Destino</em></span>
      </a>
      <nav class="nav" aria-label="Main">{nav}
      </nav>
      <div class="hdr__end">
        <div class="lang" role="group" aria-label="Language">
          <button type="button" data-lang="en" aria-pressed="true">EN</button>
          <button type="button" data-lang="my" aria-pressed="false" lang="my">မြန်မာ</button>
        </div>
        <a class="hdr__login" href="{APP_LOGIN}"><span data-i18n="nav.login">Login</span></a>
        <a class="btn btn--sm hdr__apply" href="{APP_APPLY}"><span data-i18n="nav.apply">Apply</span>{ARROW}</a>
        <button class="burger" id="burger" aria-label="Menu" aria-expanded="false" aria-controls="mmenu"><span></span><span></span><span></span></button>
      </div>
    </div>
    <div class="mmenu" id="mmenu">{nav}
      <div class="mmenu__cta">
        <a class="mmenu__login" href="{APP_LOGIN}"><span data-i18n="nav.login">Login</span></a>
        <a class="mmenu__apply" href="{APP_APPLY}"><span data-i18n="nav.apply">Apply</span>{ARROW}</a>
      </div>
    </div>
  </div>
</header>'''

def footer(home, pre=None):
    cpre = "countries/" if home else "../countries/"
    pre = pre if pre is not None else ("services/" if home else "")
    idx = "" if home else "../index.html"
    brand = "#top" if home else "../index.html"
    links = "".join(f'<li><a href="{pre}{s["id"]}.html" data-s="{s["id"]}|t">{esc(s["en"]["t"])}</a></li>' for s in SERVICES)
    return f'''
<footer class="ftr">
  <div class="ftr__big" aria-hidden="true">EDO</div>
  <div class="wrap">
    <div class="ftr__grid">
      <div>
        <a class="logo" href="{brand}" aria-label="Eminent Destino">
          <img class="logo__img" alt="Eminent Destino" referrerpolicy="no-referrer" decoding="async">
          <span class="logo__fb"><b>EDO</b><em>Eminent Destino</em></span>
        </a>
        <p style="margin-top:1rem;max-width:34ch" data-i18n="ft.line">Eminent Destino is a company built for Southeast Asia's digital creators.</p>
      </div>
      <div>
        <h3 data-i18n="ft.services">Services</h3>
        <ul>{links}</ul>
      </div>
      <div>
        <h3 data-i18n="ft.offices">Offices</h3>
        <ul class="offices">
          <li><strong data-i18n="c.sg">Singapore</strong> <em data-i18n="gl.hqs">HQ</em></li>
          <li><strong data-i18n="c.mm">Myanmar</strong></li>
          <li><strong data-i18n="c.bd">Bangladesh</strong></li>
          <li><strong data-i18n="c.ae">United Arab Emirates</strong></li>
          <li><strong data-i18n="c.us">United States</strong></li>
        </ul>
      </div>
      <div>
        <h3 data-i18n="ft.contact">Contact</h3>
        <ul>
          <li><a id="mailLink2" href="#"></a></li>
          <li><a href="https://www.facebook.com/profile.php?id=61592448591808" target="_blank" rel="noopener noreferrer">Facebook</a></li>
          <li><a href="https://t.me/+959674092920" target="_blank" rel="noopener noreferrer">Telegram · +95 9674092920</a></li>
        </ul>
      </div>
    </div>
    <div class="ftr__markets"><span data-i18n="nav.markets">Markets</span>
      <a href="{cpre}singapore.html" data-i18n="c.sg">Singapore</a><a href="{cpre}myanmar.html" data-i18n="c.mm">Myanmar</a><a href="{cpre}thailand.html" data-i18n="c.th">Thailand</a>
    </div>
    <div class="ftr__legal">
      <span>© <span id="yr">2027</span> EMINENT DESTINO PTE. LTD. <span data-i18n="ft.rights">All rights reserved.</span></span>
      <a href="{'' if home else '../'}singapore-data-protection.html" data-i18n="ft.dp">Singapore Data Protection</a>
      <a href="#top" data-i18n="ft.top">Back to top</a>
    </div>
    <p class="ftr__note" data-i18n="ft.note">Some of our services and payout options may not be available in every country because of local restrictions. We provide our services through our branches in different countries.</p>
  </div>
</footer>'''

def options():
    return "".join(f'<option value="{s["id"]}" data-s="{s["id"]}|t">{esc(s["en"]["t"])}</option>' for s in SERVICES)

def contact(service_page):
    tint = " sec--tint" if service_page else ""
    title_key, sub_key = ("ct2.title", "ct2.sub") if service_page else ("ct.title", "ct.sub")
    title = "Ready to start? Tell us about your project." if service_page else "Your work deserves a bigger stage."
    sub = ("Send us a few details and our team will reply by email." if service_page
           else "Artists, labels, creators and media partners — let's build your global digital future from Southeast Asia.")
    return f'''
  <section class="sec{tint}" id="contact">
    <div class="wrap contact">
      <div data-reveal>
        <h2 data-i18n="{title_key}">{title}</h2>
        <p class="lead" data-i18n="{sub_key}">{sub}</p>
        {art.PLANE}
        <dl class="info">
          <div><dt>Email</dt><dd><a id="mailLink" href="#"></a></dd></div>
          <div><dt>Facebook</dt><dd><a href="https://www.facebook.com/profile.php?id=61592448591808" target="_blank" rel="noopener noreferrer">Eminent Destino</a></dd></div>
          <div><dt>Telegram</dt><dd><a href="https://t.me/+959674092920" target="_blank" rel="noopener noreferrer">+95 9674092920</a></dd></div>
          <div><dt data-i18n="ft.offices">Offices</dt><dd data-i18n="ft.edo">Singapore (HQ), Myanmar, Bangladesh, United Arab Emirates, United States</dd></div>
        </dl>
      </div>
      <form class="form" id="form" novalidate data-reveal style="--d:.12s">
        <div class="two">
          <label><span data-i18n="ct.name">Name</span><input name="name" autocomplete="name" required></label>
          <label><span data-i18n="ct.email">Email</span><input name="email" type="email" autocomplete="email" required></label>
        </div>
        <label><span data-i18n="ct.company">Company or channel</span><input name="company" autocomplete="organization"></label>
        <label><span data-i18n="ct.interest">I'm interested in</span><select name="interest" id="interest">{options()}</select></label>
        <label><span data-i18n="ct.msg">Message</span><textarea name="message"></textarea></label>
        <button class="btn" type="submit"><span data-i18n="ct.send">Send message</span>{ARROW}</button>
        <p class="msg" id="msg" role="status"></p>
      </form>
    </div>
  </section>'''

CODE_PANEL = '''
      <div class="code" data-reveal aria-label="API example" style="max-width:920px">
        <div class="code__bar">
          <i></i><i></i><i></i>
          <div class="tabs" role="tablist">
            <button role="tab" type="button" data-tab="release" aria-selected="true" data-i18n="wl.tab1">Create release</button>
            <button role="tab" type="button" data-tab="statement" aria-selected="false" data-i18n="wl.tab2">Get statement</button>
            <button role="tab" type="button" data-tab="webhook" aria-selected="false" data-i18n="wl.tab3">Webhook</button>
          </div>
        </div>
        <pre class="req" id="codeReq"></pre>
        <pre class="res" id="codeRes" aria-live="polite"></pre>
        <p class="code__note" data-i18n="wl.note">Sample only. Endpoints and fields are shared with approved partners.</p>
      </div>'''

FLOW = '''
      <div class="flow flow--solo" data-reveal>
        <div class="node"><h3 data-i18n="flow.brand">Your brand</h3><p data-i18n="flow.brandsub">Dashboard, domain, app</p></div>
        <div class="link" aria-hidden="true"></div>
        <div class="node node--hub"><b>EDO</b><p data-i18n="flow.hub">Rights, delivery, payouts</p></div>
        <div class="link" aria-hidden="true"></div>
        <div class="node">
          <h3 data-i18n="flow.dest">Global destinations</h3>
          <ul class="dests"><li>YouTube</li><li>Facebook</li><li data-i18n="flow.d3">Music platforms</li><li data-i18n="flow.d5">Film &amp; series</li></ul>
        </div>
      </div>'''

PAYOUT_CHIPS = '''
        <div class="chipgroup">
          <h3 data-i18n="mcn.methods">Payout methods</h3>
          <ul class="chips"><li data-i18n="pay.1">Bank transfer</li><li>KBZ Pay</li><li>Wave Money</li><li>PromptPay</li><li>TrueMoney</li><li data-i18n="pay.2">PayNow</li><li>GrabPay</li><li>DBS PayLah!</li><li>Payoneer</li><li>PayPal</li><li data-i18n="pay.crypto">Crypto</li><li class="more" data-i18n="pay.more">and many more</li></ul>
        </div>
        <div class="chipgroup">
          <h3 data-i18n="mcn.currency">Payout currencies</h3>
          <ul class="chips"><li>SGD</li><li>MMK</li><li>THB</li><li>USD</li><li>EUR</li><li>GBP</li></ul>
        </div>
        <p class="atoz" data-i18n="pay.atoz">Payouts from A to Z: bank transfer in every country, local wallets like KBZ Pay and PayNow, PayPal, crypto and more. We send payments to creators and partners around the world, subject to each country's rules and compliance checks.</p>'''

SITE = "https://www.eminentdestino.com"

def head(title, desc, path, service=None):
    url = SITE + path
    data = {"@context":"https://schema.org", "@type":"Organization", "name":"Eminent Destino", "alternateName":"EDO", "url":SITE+"/", "logo":SITE+"/assets/logo.jpg", "description":"A Southeast Asia focused company for creators, artists and labels.", "contactPoint":{"@type":"ContactPoint", "email":"info@eminentdestino.com", "contactType":"customer support", "availableLanguage":["English","Burmese"]}}
    if service:
        data = {"@context":"https://schema.org", "@type":"Service", "name":service["en"]["t"], "description":desc, "url":url, "provider":{"@type":"Organization", "name":"Eminent Destino", "url":SITE+"/"}, "areaServed":[{"@type":"Country", "name":"Singapore"}, {"@type":"Country", "name":"Myanmar"}, {"@type":"Country", "name":"Thailand"}, {"@type":"AdministrativeArea", "name":"Southeast Asia"}]}
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="referrer" content="no-referrer">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc).replace('"', '&quot;')}">
<link rel="canonical" href="{url}">
<link rel="icon" type="image/png" sizes="48x48" href="/favicon-48.png">
<link rel="icon" type="image/png" sizes="192x192" href="/favicon-192.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc).replace('"', '&quot;')}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Eminent Destino">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/assets/logo.jpg">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(data, ensure_ascii=False).replace('<', '\\u003c')}</script>
<meta name="theme-color" content="#FF6B00">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Instrument+Sans:wght@400;500;600&family=JetBrains+Mono:wght@400;500&family=Noto+Sans+Myanmar:wght@400;500;700&display=swap" rel="stylesheet">
<style>
{CSS}
</style>
</head>'''

def page(title, desc, root, page_id, home, main, service=None, path=None, svc_pre=None):
    path = path or ("/" if home else f"/services/{page_id}.html")
    return f'''{head(title, desc, path, service)}
<body data-root="{root}" data-page="{page_id}">
<div id="progress" aria-hidden="true"></div>
{header(home)}
<main id="top">
{main}
</main>
{footer(home, svc_pre)}
<script>
{JS}
</script>
</body>
</html>
'''

# ---------------------------------------------------------------- HOME
def tiles():
    out = []
    for i, s in enumerate(SERVICES):
        cls = "tile"
        if i == 0: cls += " tile--hot"
        if i in (4, 5): cls += " tile--soft tile--half"
        if i in (2, 3, 6, 7, 8, 9): cls += " tile--half"
        who = f'<span class="who" data-s="{s["id"]}|who">{esc(s["en"]["who"])}</span>' if "who" in s["en"] else ""
        out.append(f'''
        <a class="{cls}" href="services/{s["id"]}.html" data-tilt data-reveal style="--d:{(i%3)*0.08:.2f}s">
          {art.SERVICE_ART[s["id"]]}
          <div class="tile__top"><span class="ico">{svg(ICONS[s["id"]])}</span>{who}</div>
          <div class="tile__txt"><h3 data-s="{s["id"]}|t">{esc(s["en"]["t"])}</h3><p data-s="{s["id"]}|tag">{esc(s["en"]["tag"])}</p></div>
          <span class="go"><span data-i18n="svc.more">Learn more</span>{ARROW}</span>
        </a>''')
    return "".join(out)

NETWORK = json.load(open(f"{SRC}/network.json", encoding="utf-8"))
YT_G = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21.6 7.2a2.5 2.5 0 0 0-1.8-1.8C18.2 5 12 5 12 5s-6.2 0-7.8.4A2.5 2.5 0 0 0 2.4 7.2C2 8.8 2 12 2 12s0 3.2.4 4.8a2.5 2.5 0 0 0 1.8 1.8C5.8 19 12 19 12 19s6.2 0 7.8-.4a2.5 2.5 0 0 0 1.8-1.8c.4-1.6.4-4.8.4-4.8s0-3.2-.4-4.8zM10 15V9l5.2 3z"/></svg>'
FB_G = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M13.5 21v-8h2.7l.4-3.2h-3.1V7.8c0-.9.3-1.5 1.6-1.5h1.7V3.4c-.3 0-1.2-.1-2.2-.1-2.4 0-4 1.4-4 4.1v2.4H7.9V13h2.7v8z"/></svg>'
ARROW_UR = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17 17 7M8 7h9v9"/></svg>'
ARROW_L = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M19 12H5M11 6l-6 6 6 6"/></svg>'

def net_slider(kind, reverse):
    yt = kind == "youtube"
    glyph = YT_G if yt else FB_G
    unit_key, unit = ("net.subs", "subs") if yt else ("net.followers", "followers")
    visit_key, visit = ("net.visit.ch", "Visit channel") if yt else ("net.visit.pg", "Visit page")
    cards = []
    for c in NETWORK[kind]:
        slug = c["slug"]
        banner = (f'<img src="assets/channels/{slug}-banner.jpg" alt="" loading="lazy">' if c["banner"]
                  else f'<img class="is-blur" src="assets/channels/{slug}-avatar.jpg" alt="" loading="lazy">')
        plat = "YouTube" if yt else "Facebook"
        cards.append(f'''
          <div class="slide"><a class="ncard" href="{c["url"]}" target="_blank" rel="noopener noreferrer">
            <div class="ncard__banner">{banner}<span class="ncard__ed"><i></i>Eminent Destino</span><span class="ncard__plat" title="{plat}">{glyph}</span></div>
            <span class="ncard__avatar"><img src="assets/channels/{slug}-avatar.jpg" alt="{esc(c["name"])}" loading="lazy" width="96" height="96"></span>
            <h3>{esc(c["name"])}</h3>
            <p class="ncard__handle" dir="ltr">{esc(c["handle"])}</p>
            <div class="ncard__stat"><b>{c["followers"]}</b><span data-i18n="{unit_key}">{unit}</span></div>
            <span class="ncard__cta"><span data-i18n="{visit_key}">{visit}</span><i>{ARROW_UR}</i></span>
          </a></div>''')
    more_key, more = ("net.more.ch", "&amp; Many Other Channels") if yt else ("net.more.pg", "&amp; Many Other Pages")
    cards.append(f'''
          <div class="slide"><div class="ncard ncard--more"><i class="ring" aria-hidden="true"></i><span class="ncard__big" aria-hidden="true">{glyph}</span><span class="plus" aria-hidden="true">+</span><h3 data-i18n="{more_key}">{more}</h3></div></div>''')
    a = ("net.yt.a", "YouTube Channels") if yt else ("net.fb.a", "Facebook Pages")
    return f'''
      <div class="slider" data-slider data-dir="{-1 if reverse else 1}" data-reveal>
        <div class="wrap slider__head">
          <div>
            <p class="net__eyebrow"><span class="net__ico">{glyph}</span><span data-i18n="net.eyebrow">Our network</span></p>
            <h2 class="net__title"><span data-i18n="{a[0]}">{a[1]}</span> <span class="ed-grad" data-i18n="net.we">We Manage</span></h2>
          </div>
          <div class="slider__arrows">
            <button type="button" data-step="-1" aria-label="Previous" data-i18n-aria="net.prev">{ARROW_L}</button>
            <button type="button" data-step="1" aria-label="Next" data-i18n-aria="net.next">{ARROW}</button>
          </div>
        </div>
        <div class="slider__track" tabindex="0">{"".join(cards)}
        </div>
        <div class="slider__dots" aria-hidden="true"></div>
      </div>'''

def network():
    return f'''
  <section class="sec sec--tint net" id="network">
    <div class="net__stack">{net_slider("youtube", False)}{net_slider("facebook", True)}
    </div>
  </section>
'''

# ---------------------------------------------------------------- DATA PROTECTION PAGE (not indexed, linked from footer only)
DP_EMAIL = "dpo@eminentdestino.com"
DP_ICONS = [
 '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 16l1-3 5-5 2 2-5 5z"/>',
 '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1.1-4.6A8 8 0 1 1 21 12z"/><path d="M9.6 9.4a2.4 2.4 0 1 1 3.4 2.2c-.6.3-1 .8-1 1.4M12 16.2v.1"/>',
 '<path d="M12 3l8 3v6c0 4.6-3.2 7.6-8 9-4.8-1.4-8-4.4-8-9V6z"/><path d="M12 8v5M12 16.2v.1"/>',
]
def dp_main():
    help_items = [("dp.h1a", "Personal data access and correction requests"),
                  ("dp.h2a", "Privacy and data protection enquiries"),
                  ("dp.h3a", "Personal data complaints and concerns")]
    help_html = "".join(f'''
        <article class="dp-help__i" data-reveal style="--d:{i*0.1:.1f}s">
          <span class="dp-help__ico">{svg(DP_ICONS[i])}</span><span class="dp-help__n">0{i+1}</span>
          <h3 data-i18n="{k}">{t}</h3>
        </article>''' for i, (k, t) in enumerate(help_items))
    return f'''
  <section class="dp-hero">
    <div class="dp-hero__glow" aria-hidden="true"></div>
    <div class="wrap dp-hero__grid">
      <div class="dp-hero__txt">
        <p class="dp-eyebrow" data-in style="--i:0"><i></i><span data-i18n="dp.eyebrow">Privacy Center</span></p>
        <p class="dp-kicker" data-in style="--i:1" data-i18n="dp.kicker">Data Protection &amp; Privacy</p>
        <h1 data-in style="--i:2" data-i18n="dp.h1">Your Privacy Matters.</h1>
        <p class="dp-lead" data-in style="--i:3" data-i18n="dp.lead">We are committed to protecting personal data and addressing privacy-related enquiries in accordance with Singapore's Personal Data Protection Act (PDPA).</p>
        <div class="dp-badges" data-in style="--i:4"><span>PDPA</span><span>Singapore</span><span>DPO</span></div>
      </div>
      <div class="dp-hero__art" data-in style="--i:2">{art.SHIELD}</div>
    </div>
  </section>

  <section class="sec dp-dpo">
    <div class="wrap dp-dpo__grid">
      <div data-reveal>
        <h2 data-i18n="dp.h2">Our Data Protection Officer</h2>
        <p class="lead" data-i18n="dp.p">For questions, requests or concerns regarding the handling of personal data, please contact our designated Data Protection Officer.</p>
        <a class="btn" href="mailto:{DP_EMAIL}"><span data-i18n="dp.cta">Email our DPO</span>{ARROW}</a>
      </div>
      <article class="dp-card" data-reveal style="--d:.12s">
        <div class="dp-card__top"><span class="dp-card__seal">{svg(DP_ICONS[2])}</span><div><b>PDPA</b><span data-i18n="dp.badge">Official data protection contact</span></div></div>
        <dl class="dp-rows">
          <div><dt data-i18n="dp.company">Company</dt><dd>EMINENT DESTINO PTE. LTD.</dd></div>
          <div><dt data-i18n="dp.uen">Registration (UEN)</dt><dd class="mono">202650759E</dd></div>
          <div><dt data-i18n="dp.dpo">DPO</dt><dd class="dp-who"><span class="dp-av">RJ</span>Ramjanur Rahman Jahin</dd></div>
          <div><dt data-i18n="dp.contact">Data protection contact</dt><dd><a href="mailto:{DP_EMAIL}">{DP_EMAIL}</a></dd></div>
        </dl>
      </article>
    </div>
  </section>

  <section class="sec sec--tint dp-helpsec">
    <div class="wrap">
      <h2 data-reveal data-i18n="dp.help">How We Can Help</h2>
      <div class="dp-help">{help_html}
      </div>
      <p class="dp-foot" data-reveal data-i18n="dp.foot">EMINENT DESTINO PTE. LTD. · Singapore</p>
    </div>
  </section>
'''

def dp_page():
    html = page("Singapore Data Protection | Eminent Destino", "", "", "dp", True, dp_main())
    # private page: no description, canonical, social or structured data; ask crawlers not to index it
    html = re.sub(r'<meta name="description"[^\n]*\n', '', html)
    html = re.sub(r'<link rel="canonical"[^\n]*\n', '', html)
    html = re.sub(r'<meta property="og:[^\n]*\n', '', html)
    html = re.sub(r'<meta name="twitter:[^\n]*\n', '', html)
    html = re.sub(r'<script type="application/ld\+json">[^\n]*</script>\n', '', html)
    html = html.replace('<meta name="referrer" content="no-referrer">', '<meta name="robots" content="noindex, nofollow, noarchive">\n<meta name="referrer" content="no-referrer">', 1)
    # sits at the site root but is not the home page: header/brand links go back to index.html
    for h in ("#services", "#mcn", "#partners", "#contact"):
        html = html.replace(f'href="{h}"', f'href="index.html{h}"')
    html = html.replace('class="logo" href="#top"', 'class="logo" href="index.html"')
    return html

def access():
    return f'''
  <section class="ac" id="access">
    <div class="ac__glow" aria-hidden="true"></div>
    <div class="wrap">
      <div class="ac__head" data-reveal>
        <p class="ac__eyebrow"><i></i><span data-i18n="ac.eyebrow">Partner access</span></p>
        <h2 data-i18n="ac.h2">Already with us, or ready to join?</h2>
      </div>
      <div class="ac__grid">
        <a class="ac__card ac__card--login" href="{APP_LOGIN}" data-reveal>
          <span class="ac__tag" data-i18n="nav.login">Login</span>
          {art.LOGIN_ART}
          <h3 data-i18n="nav.login">Login</h3>
          <p data-i18n="ac.login.p">Already a partner? Sign in to your EDO account.</p>
          <span class="ac__cta"><span data-i18n="ac.login.cta">Sign in to your account</span><i>{ARROW}</i></span>
        </a>
        <a class="ac__card ac__card--apply" href="{APP_APPLY}" data-reveal style="--d:.12s">
          <span class="ac__tag" data-i18n="nav.apply">Apply</span>
          {art.APPLY_ART}
          <h3 data-i18n="nav.apply">Apply</h3>
          <p data-i18n="ac.apply.p">New to EDO? Send your application and our team will review it.</p>
          <span class="ac__cta"><span data-i18n="ac.apply.cta">Apply now</span><i>{ARROW}</i></span>
        </a>
      </div>
    </div>
  </section>
'''

# ---------------------------------------------------------------- SEA MARKETS
FOCUS = [("sg", "Singapore", "Our headquarters and regional hub.", "SG"),
         ("mm", "Myanmar", "Our office and operations.", "MM"),
         ("th", "Thailand", "Creator and music services for Thai creators and companies.", "TH")]
OTHERS = [("my", "Malaysia"), ("id", "Indonesia"), ("vn", "Vietnam"), ("ph", "Philippines"),
          ("kh", "Cambodia"), ("la", "Laos"), ("bn", "Brunei")]
# pin positions on the stylised map (left %, top %)
PINS = {"mm": (26, 27), "th": (41, 45), "sg": (50, 80), "my": (45, 63), "id": (66, 88), "vn": (62, 38),
        "ph": (84, 36), "kh": (53, 56), "la": (47, 32), "bn": (70, 66)}

SLUG = {"sg": "singapore", "mm": "myanmar", "th": "thailand"}

def markets():
    pins = ""
    for code, name, _d, _c in FOCUS:
        x, y = PINS[code]
        pins += f'<span class="seapin seapin--main" style="left:{x}%;top:{y}%"><i></i><b data-i18n="c.{code}">{name}</b></span>'
    for code, name in OTHERS:
        x, y = PINS[code]
        pins += f'<span class="seapin" style="left:{x}%;top:{y}%"><i></i><b data-i18n="c.{code}">{name}</b></span>'
    cards = "".join(f'''
        <a class="mk-card" href="countries/{SLUG[code]}.html" data-reveal style="--d:{n*0.1:.1f}s">
          <span class="mk-card__code" aria-hidden="true">{c}</span>
          <h3 data-i18n="c.{code}">{name}</h3>
          <p data-i18n="mk.d.{code}">{d}</p>
          <span class="mk-card__go"><span data-i18n="cty.go">View country page</span>{ARROW}</span>
        </a>''' for n, (code, name, d, c) in enumerate(FOCUS))
    chips = "".join(f'<li data-i18n="c.{code}">{name}</li>' for code, name in OTHERS)
    return f'''
  <section class="sec mk" id="markets">
    <div class="wrap">
      <div class="mk__top">
        <div data-reveal>
          <p class="mk__eyebrow"><i></i><span data-i18n="mk.eyebrow">Where we work</span></p>
          <h2 data-i18n="mk.h2">Southeast Asia. One platform.</h2>
          <p class="lead" data-i18n="mk.p">Our main focus markets are Singapore, Myanmar and Thailand, and we support creators, artists and labels across the wider SEA region.</p>
        </div>
        <div class="seamap" data-reveal style="--d:.12s" aria-hidden="true">
          <span class="seamap__wm">SEA</span>
          <svg class="seamap__lines" viewBox="0 0 100 100" preserveAspectRatio="none"><path d="M26 27Q27 42 41 45"/><path d="M41 45Q39 66 50 80"/><path d="M26 27Q12 62 50 80"/></svg>
          {pins}
        </div>
      </div>
      <div class="mk__cards">{cards}
      </div>
      <div class="mk__more" data-reveal>
        <span data-i18n="mk.more">And creators across the rest of SEA</span>
        <ul>{chips}</ul>
      </div>
    </div>
  </section>
'''

def sea_strip():
    chips = "".join(f'<li data-i18n="c.{code}">{name}</li>' for code, name, _d, _c in FOCUS) + \
            "".join(f'<li data-i18n="c.{code}">{name}</li>' for code, name in OTHERS)
    return f'''
  <section class="sec sea-strip">
    <div class="wrap" data-reveal>
      <p class="mk__eyebrow"><i></i><span data-i18n="mk.strip">Available across Southeast Asia</span></p>
      <ul class="sea-strip__chips">{chips}</ul>
    </div>
  </section>
'''

def why_section():
    pillars = [("why.1", "Everything in one place", "YouTube MCN, Facebook Pages, distribution, publishing, copyright, film protection, white label, API, video production and funding, all with one team."),
               ("why.2", "Pay from A to Z", "Bank transfer, KBZ Pay, crypto, PayNow, GrabPay, Payoneer, PayPal and many more. We aim to send your payment wherever you are, subject to local rules."),
               ("why.3", "Branches in different countries", "Our branches across countries let us provide services where restrictions apply elsewhere."),
               ("why.4", "A higher standard of service", "We hold ourselves to a higher standard than the typical provider: clear statements, honest guidance and a team that knows your market.")]
    cards = "".join(f'''
        <article class="why__i" data-reveal style="--d:{n*0.08:.2f}s">
          <span class="why__n" aria-hidden="true">0{n+1}</span>
          <h3 data-i18n="{k}t">{t}</h3>
          <p data-i18n="{k}d">{d}</p>
        </article>''' for n, (k, t, d) in enumerate(pillars))
    methods = ["Bank transfer", "KBZ Pay", "Wave Money", "PromptPay", "TrueMoney", "PayNow", "GrabPay", "DBS PayLah!", "Payoneer", "PayPal", "Crypto", "and many more"]
    keys = {"Bank transfer": "pay.1", "Crypto": "pay.crypto", "and many more": "pay.more"}
    ticker = "".join(f'<div class="marquee__item"' + (f' data-i18n="{keys[m]}"' if m in keys else '') + f'>{m}</div>' for m in methods * 2)
    return f'''
  <section class="sec why" id="why">
    <div class="wrap why__grid">
      <div data-reveal>
        <p class="why__eyebrow"><i></i><span data-i18n="why.eyebrow">Why Eminent Destino</span></p>
        <h2 data-i18n="why.title">All in one platform. Everything in one place.</h2>
        <p class="lead" data-i18n="why.lead">Most providers do one thing. We cover everything a creator, label or partner needs under one roof, and we hold ourselves to a higher standard of service than the others.</p>
        <a class="btn" href="{APP_APPLY}"><span data-i18n="pt.btn1">Join us</span>{ARROW}</a>
      </div>
      <div class="why__cards">{cards}
      </div>
    </div>
    <div class="marquee why__ticker" aria-hidden="true"><div class="marquee__track">{ticker}</div></div>
  </section>
'''

def marquee():
    items = "".join(f'<div class="marquee__item" data-s="{s["id"]}|t">{esc(s["en"]["t"])}</div>' for s in SERVICES)
    return items + items

MCN_ROWS = [
 ("Put your channels under our network", "YouTube MCN means YouTube Multi-Channel Network. Place your channels under our network at a low revenue share. After a quick channel review, our team handles onboarding and setup.",
  '<circle cx="9" cy="8" r="3.2"/><path d="M3.5 19c.6-3 2.7-4.7 5.5-4.7s4.9 1.7 5.5 4.7"/><path d="M16 5.5a3 3 0 0 1 0 5.8M18 14.6c1.6.6 2.6 2.1 3 4.4"/>'),
 ("Channel policy issues and guidance", "Get help with channel policy issues and guidance on all kinds of YouTube policies, so your channel stays in good standing. We can't promise approval where platform policy doesn't allow it.",
  '<path d="M12 3l8 3v6c0 4.5-3.2 7.8-8 9-4.8-1.2-8-4.5-8-9V6z"/><path d="M9 12l2.2 2.2L15.5 10"/>'),
 ("Monthly, on-time payments", "You are paid every month, on time, with clear statements that show how your earnings were calculated.",
  '<rect x="3" y="5" width="18" height="16" rx="3"/><path d="M3 10h18M8 3v4M16 3v4"/>'),
 ("Content editing and production", "Get content editing and production support for your channel, so you can focus on creating.",
  '<rect x="3" y="9" width="18" height="11" rx="2"/><path d="M3 9l3-5h4L7 9M10 9l3-5h4l-3 5M17 9l3-5"/>'),
 ("Payouts by country", "Payout currency and method depend on your country. We pay in SGD, MMK, THB, USD, EUR and GBP. See your country page for the details.",
  '<path d="M7 7h11l-3-3M17 17H6l3 3"/>'),
 ("A low revenue share", "Creators and partners get a low revenue share with no hidden EDO fees. Any personal or local taxes remain your responsibility.",
  '<path d="M4 19V9M10 19V5M16 19v-7M22 19H2"/>'),
 ("Dedicated support team", "Talk to a team that understands creators, payments and everyday channel problems.",
  '<path d="M4 5h16v11H9l-5 4z"/><path d="M8.5 9.5h7M8.5 12.5h4"/>'),
]
def mcn_rows():
    return "".join(f'''
        <li class="row" data-row>
          <span class="ico">{svg(ic)}</span>
          <div><h3 data-i18n="mcn.{i+1}t">{esc(t)}</h3><p data-i18n="mcn.{i+1}d">{esc(d)}</p></div>
        </li>''' for i, (t, d, ic) in enumerate(MCN_ROWS))

WL_FEATS = [
 ("White-label dashboard", "Your logo, your domain, your colors. Your partners never see another brand."),
 ("REST API", "Create releases, upload catalogs and pull statements straight from your own system."),
 ("Webhooks", "Get notified about delivery status, claims and payouts as they happen."),
 ("Sub-accounts and roles", "Give every label or creator their own login and permissions."),
 ("Royalty reporting", "Clear statements and split rules you can pass on to your own users."),
 ("Integration support", "A named EDO contact helps your team go live and stay live."),
]
def wl_feats():
    return "".join(f'''
            <div class="feat">{CHECK}<div><h3 data-i18n="wl.{i+1}t">{esc(t)}</h3><p data-i18n="wl.{i+1}d">{esc(d)}</p></div></div>''' for i, (t, d) in enumerate(WL_FEATS))

def home_main():
    return f'''
  <section class="hero" id="hero">
    <div class="hero__media">
      <video id="heroVideo" autoplay muted loop playsinline preload="auto" disablepictureinpicture disableremoteplayback aria-hidden="true"></video>
    </div>
    <div class="eqbars" id="eqbars" aria-hidden="true"></div>
    <div class="hero__shade"></div>
    <button type="button" class="playbtn" id="playBtn" hidden><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg><span data-i18n="play.btn">Tap to play video</span></button>
    <div class="wrap hero__inner">
      <p class="hero__badge" data-in style="--i:0"><i></i><span data-i18n="hero.badge">Empowering Southeast Asia's Digital Ecosystem</span></p>
      <h1 data-in style="--i:1"><span data-i18n="hero.l1">SEA's creators.</span><span data-i18n="hero.l2">Global reach.</span></h1>
      <p class="hero__lead" data-in style="--i:2" data-i18n="hero.lead">YouTube and Facebook monetization, music distribution, publishing, copyright protection and more — plus white-label and API services for B2B partners.</p>
      <div class="hero__cta" data-in style="--i:3">
        <a class="btn btn--white" href="#services"><span data-i18n="hero.cta1">Explore services</span>{ARROW}</a>
        <a class="btn btn--ghost" href="#contact" data-interest="youtube-mcn"><span data-i18n="hero.cta2">Join the MCN</span></a>
      </div>
    </div>
  </section>

  <div class="marquee" aria-hidden="true"><div class="marquee__track">{marquee()}</div></div>
{network()}
{access()}

  <section class="sec" id="about">
    <div class="wrap">
      <div class="about">
        <div data-reveal>
          <h2 data-i18n="about.title">One company. One platform for Southeast Asia.</h2>
          <p data-i18n="about.p">Eminent Destino is a company built to give creators, artists and labels across Southeast Asia a better service than the options available today.</p>
          {art.MAP}
        </div>
        <div class="stats" data-reveal style="--d:.15s">
          <div class="stat"><b data-count="10">0</b><span data-i18n="stat.1">Services</span></div>
          <div class="stat"><b class="sm" data-i18n="stat.2v">A to Z</b><span data-i18n="stat.2">Payout methods</span></div>
          <div class="stat"><b class="sm" data-i18n="stat.3v">6 currencies</b><span data-i18n="stat.3">Payout currencies</span></div>
          <div class="stat"><b class="sm" data-i18n="stat.4v">Monthly</b><span data-i18n="stat.4">Payout cycle</span></div>
        </div>
      </div>
      <div class="glance">
        <article class="glance__i" data-reveal>
          <span class="glance__code" aria-hidden="true">SG</span>
          <small data-i18n="gl.hq">Headquarters</small>
          <strong data-i18n="c.sg">Singapore</strong>
        </article>
        <article class="glance__i" data-reveal style="--d:.1s">
          <span class="glance__code" aria-hidden="true">MM</span>
          <small data-i18n="gl.offices">Offices</small>
          <strong data-i18n="gl.offices.v">Myanmar · Bangladesh · UAE · USA</strong>
        </article>
      </div>
    </div>
  </section>

{markets()}
  <section class="sec sec--tint" id="services">
    <div class="wrap">
      <div class="svc-head" data-reveal>
        <h2 data-i18n="svc.title">Everything your music and channels need.</h2>
        <p data-i18n="svc.sub">Ten services, one partner. Open any service to see how it works.</p>
      </div>
      <div class="explorer" data-reveal>
        <div class="explorer__intro"><p data-i18n="explore.label">FIND YOUR STARTING POINT</p><h3 data-i18n="explore.title">What do you need help with?</h3></div>
        <div class="explorer__choices" role="group" aria-label="Choose a service" data-i18n-aria="explore.aria">
          <button type="button" data-explore="youtube-mcn" aria-pressed="true" data-i18n="explore.creator">My YouTube channel</button>
          <button type="button" data-explore="music-distribution" aria-pressed="false" data-i18n="explore.artist">My music release</button>
          <button type="button" data-explore="white-label" aria-pressed="false" data-i18n="explore.partner">My creator business</button>
        </div>
        <div class="explorer__result" aria-live="polite"><div><strong id="explorerName"></strong><p id="explorerText"></p></div><a class="go" id="explorerLink" href="services/youtube-mcn.html"><span data-i18n="explore.action">Explore this service</span>{ARROW}</a></div>
      </div>
      <div class="bento">{tiles()}
      </div>
    </div>
  </section>

{why_section()}
  <section class="sec" id="mcn">
    <div class="wrap mcn">
      <div class="mcn__side" data-reveal>
        <h2 data-i18n="mcn.title">YouTube MCN. Your channels, our network.</h2>
        <p class="lead" data-i18n="mcn.intro">YouTube MCN means YouTube Multi-Channel Network. Put your channels under our network at a low revenue share and get great service: content editing and production, help with channel policy issues and all kinds of guidance. Join us.</p>{PAYOUT_CHIPS}
        <a class="btn" href="#contact" data-interest="youtube-mcn"><span data-i18n="mcn.cta">Join the MCN</span>{ARROW}</a>
        {art.STUDIO}
      </div>
      <ul class="rows">{mcn_rows()}
      </ul>
    </div>
  </section>

  <section class="sec wl" id="partners">
    <div class="wrap">
      <div class="pt__head" data-reveal>
        <p class="pt__eyebrow"><i></i><span data-i18n="pt.eyebrow">White label &amp; API partners</span></p>
        <h2 class="pt__title" data-i18n="pt.title">Partner with Eminent Destino.</h2>
        <p class="pt__lead" data-i18n="pt.lead">Any B2B company in Myanmar, Thailand or anywhere in Southeast Asia can partner with us. We work fully under your branding, white label everything and cooperate with you end to end. Just email us.</p>
        <div class="pt__open"><span data-i18n="pt.open">Open to companies in</span>
          <a href="countries/myanmar.html" data-i18n="c.mm">Myanmar</a><a href="countries/thailand.html" data-i18n="c.th">Thailand</a><a href="countries/singapore.html" data-i18n="c.sg">Singapore</a>
        </div>
      </div>
      <ul class="pt__chips" data-reveal>
        <li>{CHECK}<span data-i18n="pt.f1">Full branding: your name, logo and domain</span></li>
        <li>{CHECK}<span data-i18n="pt.f2">White label for media companies</span></li>
        <li>{CHECK}<span data-i18n="pt.f3">Royalty reporting tools</span></li>
        <li>{CHECK}<span data-i18n="pt.f4">Music distribution under your brand</span></li>
        <li>{CHECK}<span data-i18n="pt.f5">A very low revenue share</span></li>
      </ul>
      <div class="pt__cards">
        <article class="pt__card" data-reveal>
          <div class="pt__art">{art.SERVICE_ART["white-label"]}</div>
          <h3 data-i18n="pt.c1t">White label</h3>
          <p data-i18n="pt.c1d">Run our platform under your own brand: your name, your logo, your domain.</p>
        </article>
        <article class="pt__card" data-reveal style="--d:.1s">
          <div class="pt__art">{art.SERVICE_ART["api"]}</div>
          <h3 data-i18n="pt.c2t">API services</h3>
          <p data-i18n="pt.c2d">Connect your own platform straight to ours and automate the work.</p>
        </article>
        <article class="pt__card" data-reveal style="--d:.2s">
          <div class="pt__art">{art.RATE_ART}</div>
          <h3 data-i18n="pt.c3t">Custom rates</h3>
          <p data-i18n="pt.c3d">Partners get custom rates with a very low revenue share. Tell us about your business and we will make you an offer.</p>
        </article>
      </div>
      <div class="pt__join" data-reveal>
        <div><h3 data-i18n="pt.join">Join us.</h3><p data-i18n="pt.joinp">Tell us about your company and our team will get back to you.</p></div>
        <div class="pt__btns">
          <a class="btn" href="{APP_APPLY}"><span data-i18n="pt.btn1">Join us</span>{ARROW}</a>
          <a class="btn btn--dark" href="mailto:info@eminentdestino.com"><span data-i18n="pt.mail">Email us</span></a>
          <a class="btn btn--dark" href="#contact" data-interest="api"><span data-i18n="wl.cta1">Request API access</span></a>
        </div>
      </div>
      <h2 class="wl__sub" data-reveal data-i18n="pt.sub">Everything included</h2>
      <div class="wl__grid">
        <div data-reveal>
          <div class="feats">{wl_feats()}
          </div>
          <div class="wl__cta">
            <a class="btn btn--ghost" href="services/white-label.html"><span data-i18n="wl.cta2">See white-label services</span></a>
          </div>
        </div>
        {CODE_PANEL.replace(' style="max-width:920px"', ' style="--d:.15s"')}
      </div>
      {FLOW.replace("flow flow--solo", "flow")}
    </div>
  </section>
{contact(False)}
'''

# ---------------------------------------------------------------- SERVICE PAGES
def service_details(s):
    sid = s["id"]; en = s["en"]
    def field(key, tag="span", attrs=""):
        parts = key.split(".")
        value = en[parts[0]] if len(parts) == 1 else en[parts[0]][int(parts[1])]
        return f'<{tag} data-s="{sid}|{key}" {attrs}>{esc(value)}</{tag}>'
    cards = "".join(f'''<article class="service-card" data-reveal style="--d:{k*.08:.2f}s">
      <span class="service-card__number" aria-hidden="true">0{k+1}</span>
      {field(f"focus.{k*2}", "h3")}{field(f"focus.{k*2+1}", "p")}</article>''' for k in range(3))
    checklist = "".join(f'<li>{CHECK}{field(f"prepare.{k}")}</li>' for k in range(len(en["prepare"])))
    faqs = "".join(f'''<details class="service-faq" data-reveal open>
      <summary>{field(f"faq.{k}")}<span class="service-faq__icon" aria-hidden="true"></span></summary>
      {field(f"faq.{k+1}", "p")}</details>''' for k in range(0, len(en["faq"]), 2))
    return f'''
  <section class="sec" id="service-details">
    <div class="wrap">
      <div class="service-heading" data-reveal>
        <p class="service-eyebrow" data-i18n="detail.eyebrow">The service, explained</p>
        {field("detailTitle", "h2")}{field("detailIntro", "p", 'class="lead"')}
      </div>
      <div class="service-grid">{cards}</div>
    </div>
  </section>
  <section class="sec sec--tint" id="why-edo">
    <div class="wrap service-reasons">
      <div data-reveal><p class="service-eyebrow" data-i18n="detail.partner">Your EDO partnership</p>
        {field("whyTitle", "h2")}{field("why", "p", 'class="lead"')}
        <a class="btn" href="#contact" data-interest="{sid}"><span data-i18n="detail.talk">Let's talk about your project</span>{ARROW}</a>
      </div>
      <aside class="service-prepare" data-reveal style="--d:.12s">
        <span class="ico" aria-hidden="true">{svg(ICONS[sid])}</span>
        <h3 data-i18n="detail.prepare">What to prepare</h3>
        <p data-i18n="detail.prepareNote">A few details help us make the first conversation useful.</p>
        <ul class="sp-list">{checklist}</ul>
      </aside>
    </div>
  </section>''', f'''
  <section class="sec" id="questions">
    <div class="wrap service-questions">
      <div data-reveal><p class="service-eyebrow" data-i18n="detail.before">Before you start</p>
        <h2 data-i18n="detail.faq">Good questions. Clear answers.</h2>
        <p class="lead" data-i18n="detail.faqNote">Explore the details, then talk to us about your own project.</p>
      </div>
      <div>{faqs}</div>
    </div>
    </section>'''

def mcn_extra():
    en = MCN_COPY["en"]
    def t(key, tag="p", cls=""):
        attr = f' class="{cls}"' if cls else ""
        return f'<{tag}{attr} data-i18n="{key}">{esc(en[key])}</{tag}>'
    pain = "".join(f'<article data-reveal style="--d:{i*.07:.2f}s"><span>0{i+1}</span>{t("mcn.pain"+str(i+1)+"h","h3")}{t("mcn.pain"+str(i+1)+"p")}</article>' for i in range(3))
    benefits = "".join(f'<article data-reveal style="--d:{(i%3)*.08:.2f}s"><span aria-hidden="true">✦</span>{t("mcn.benefit"+str(i+1)+"h","h3")}{t("mcn.benefit"+str(i+1)+"p")}</article>' for i in range(8))
    oo_steps = "".join(f'<article data-reveal style="--d:{i*.08:.2f}s"><span>0{i+1}</span>{t("mcn.oo"+str(i+1)+"h","h3")}{t("mcn.oo"+str(i+1)+"p")}</article>' for i in range(3))
    return f'''
  <section class="sec mcn-story sec--line" id="mcn-route">
    <div class="wrap">
      <div class="mcn-story__heading" data-reveal>{t("mcn.eyebrow","p","service-eyebrow")}{t("mcn.routeh","h2")}{t("mcn.routep","p","lead")}</div>
      <div class="mcn-pains">{pain}</div>
      <div class="mcn-bridge" data-reveal><span class="mcn-bridge__mark">EDO</span><div>{t("mcn.bridgeh","h3")}{t("mcn.bridgep")}</div></div>
    </div>
  </section>
  <section class="sec mcn-oo" id="mcn-oo"><div class="wrap">
    <div class="mcn-story__heading" data-reveal>{t("mcn.ooeye","p","service-eyebrow")}{t("mcn.ooh","h2")}{t("mcn.oop","p","lead")}</div>
    <div class="mcn-oo__grid">{oo_steps}</div>
    {t("mcn.oonote","p","mcn-note")}
  </div></section>
  <section class="sec sec--tint" id="mcn-payments">
    <div class="wrap">
      <div class="mcn-story__heading" data-reveal>{t("mcn.payeye","p","service-eyebrow")}{t("mcn.payh","h2")}{t("mcn.payp","p","lead")}</div>
      <div class="mcn-timeline" data-reveal>
        <div><span>01</span>{t("mcn.jan","h3")}{t("mcn.mar")}</div>
        <div><span>02</span>{t("mcn.feb","h3")}{t("mcn.apr")}</div>
        <div><span>03</span>{t("mcn.march","h3")}{t("mcn.may")}</div>
      </div>
      <div class="mcn-settlement" data-reveal>{t("mcn.settleh","h3")}{t("mcn.settlep")}</div>
      <div class="mcn-calculator" data-reveal>
        <div>{t("mcn.calch","h3")}{t("mcn.calcp")}
          <label for="mcnEarnings" data-i18n="mcn.input">Finalized channel revenue (USD)</label>
          <div class="mcn-calculator__input"><span>$</span><input type="number" id="mcnEarnings" min="0" step="1" value="1000" inputmode="decimal"></div>
        </div>
        <div class="mcn-calculator__result"><p data-i18n="mcn.share">Your share · example 80/20 agreement</p><output id="mcnResult" for="mcnEarnings">$800.00</output><p data-i18n="mcn.calcfoot">Example before any applicable withholding, transfer charges or adjustments. Your agreement and final statement control the actual amount.</p></div>
      </div>
      <div class="mcn-tax-policy" data-reveal><strong>0%</strong><div>{t("mcn.zeroh","h3")}{t("mcn.zerop")}</div></div>
      {t("mcn.tax","p","mcn-note")}
    </div>
  </section>
  <section class="sec mcn-support" id="mcn-support">
    <div class="wrap"><div class="mcn-story__heading" data-reveal>{t("mcn.supporteye","p","service-eyebrow")}{t("mcn.supporth","h2")}{t("mcn.supportp","p","lead")}</div><div class="mcn-benefits">{benefits}</div>
      <div class="mcn-addons" data-reveal>{t("mcn.addonsh","h3")}{t("mcn.addonsp")}</div>
    </div>
  </section>
  <section class="sec sec--tint mcn-join" id="mcn-eligibility"><div class="wrap mcn-join__grid">
    <div data-reveal>{t("mcn.joinh","h2")}{t("mcn.joinp","p","lead")}
      <div class="mcn-examples"><div>{t("mcn.yesh","h3")}{t("mcn.yesp")}</div><div>{t("mcn.noh","h3")}{t("mcn.nop")}</div></div>
      <a class="btn" href="#contact" data-interest="youtube-mcn"><span data-i18n="mcn.joincta">Ask for a channel review</span>{ARROW}</a>
    </div>
    <div class="mcn-criteria" data-reveal>{t("mcn.criteriah","h3")}<ul>
      <li>{t("mcn.criteria1")}</li><li>{t("mcn.criteria2")}</li><li>{t("mcn.criteria3")}</li><li>{t("mcn.criteria4")}</li>
    </ul></div></div></section>
  <section class="sec mcn-b2b"><div class="wrap mcn-b2b__grid" data-reveal><div>{t("mcn.b2beye","p","service-eyebrow")}{t("mcn.b2bh","h2")}{t("mcn.b2bp","p","lead")}</div><div class="mcn-b2b__action">{t("mcn.b2bdetail")}<a class="btn" href="white-label.html"><span data-i18n="mcn.b2bcta">Explore B2B services</span>{ARROW}</a></div></div></section>
  <div class="wrap mcn-sources">{t("mcn.sources")} <a href="https://support.google.com/youtube/answer/2737059" target="_blank" rel="noopener noreferrer">YouTube MCN overview</a> · <a href="https://support.google.com/youtube/answer/10391273" target="_blank" rel="noopener noreferrer">MCN tax guidance</a></div>'''

def service_main(i):
    s = SERVICES[i]; sid = s["id"]; en = s["en"]
    details, questions = service_details(s)
    prev_s = SERVICES[(i - 1) % len(SERVICES)]; next_s = SERVICES[(i + 1) % len(SERVICES)]
    who = f'<span class="sp-who" data-s="{sid}|who">{esc(en["who"])}</span>' if "who" in en else ""
    bullets = "".join(f'<li>{CHECK}<span data-s="{sid}|b.{k}">{esc(b)}</span></li>' for k, b in enumerate(en["b"]))
    steps = "".join(f'<li class="step" data-reveal style="--d:{k*0.1:.1f}s"><p data-s="{sid}|s.{k}">{esc(x)}</p></li>' for k, x in enumerate(en["s"]))
    others = "".join(f'<a href="{x["id"]}.html" data-s="{x["id"]}|t">{esc(x["en"]["t"])}</a>' for x in SERVICES if x["id"] != sid)

    extra = ""
    if s["extra"] == "payout":
        extra = f'''
  <section class="sec">
    <div class="wrap payx" data-reveal>
      <h2 data-i18n="payx.title">Get paid your way.</h2>
      <p class="lead" data-i18n="payx.note">Monthly, on time. The exchange rate is shown before every payout.</p>{PAYOUT_CHIPS}
    </div>
  </section>'''
    elif s["extra"] == "api":
        extra = f'''
  <section class="sec wl">
    <div class="wrap">
      <h2 data-i18n="x.api">A sample API request</h2>{CODE_PANEL}
    </div>
  </section>'''
    elif s["extra"] == "flow":
        extra = f'''
  <section class="sec wl">
    <div class="wrap">
      <h2 data-i18n="x.flow">How it fits together</h2>{FLOW}
    </div>
  </section>'''

    return f'''
  <section class="sp-hero">
    <div class="sp-art" aria-hidden="true">{art.SERVICE_ART[sid]}</div>
    <div class="wrap">
      <nav class="crumbs" aria-label="Breadcrumb">
        <a href="../index.html" data-i18n="crumb.home">Home</a><span aria-hidden="true">/</span>
        <a href="../index.html#services" data-i18n="crumb.services">Services</a><span aria-hidden="true">/</span>
        <span data-s="{sid}|t">{esc(en["t"])}</span>
      </nav>
      <div class="sp-ico">{svg(ICONS[sid])}</div>
      <h1 data-s="{sid}|t">{esc(en["t"])}</h1>
      <p class="sp-tag" data-s="{sid}|tag">{esc(en["tag"])}</p>
      {who}
      <div class="sp-hero__cta">
        <a class="btn btn--white" href="#contact" data-interest="{sid}"><span data-i18n="sp.start">Get started</span>{ARROW}</a>
        <a class="btn btn--ghost" id="mailBtn" href="#"><span data-i18n="sp.email">Email us</span></a>
      </div>
    </div>
  </section>

  <nav class="service-jump wrap" aria-label="Service sections" data-i18n-aria="detail.nav">
    <a href="#service-details" data-i18n="detail.overview">Service overview</a>
    {'''<a href="#mcn-route" data-i18n="mcn.jump1">SEA &amp; MCN</a><a href="#mcn-oo" data-i18n="mcn.jumpoo">O&amp;O model</a><a href="#mcn-payments" data-i18n="mcn.jump2">Payments</a><a href="#mcn-eligibility" data-i18n="mcn.jump3">Eligibility</a>''' if sid == "youtube-mcn" else ""}
    <a href="#why-edo" data-i18n="detail.why">Why EDO</a>
    <a href="#how-it-works" data-i18n="sp.how">How it works</a>
    <a href="#questions" data-i18n="detail.faqShort">FAQs</a>
    <a href="#contact" data-i18n="nav.contact">Contact</a>
  </nav>

  <section class="sec sec--tint">
    <div class="wrap sp-body">
      <div data-reveal>
        <p class="lead" data-s="{sid}|p">{esc(en["p"])}</p>
        <div class="forbox"><h3 data-i18n="sp.for">Who it's for</h3><p data-s="{sid}|for">{esc(en["for"])}</p></div>
      </div>
      <div data-reveal style="--d:.1s">
        <h3 class="sp-list__h" data-i18n="sp.inc">What's included</h3>
        <ul class="sp-list">{bullets}</ul>
      </div>
    </div>
  </section>

{details}
{mcn_extra() if sid == "youtube-mcn" else ""}
  <section class="sec" id="how-it-works">
    <div class="wrap">
      <h2 class="steps-h" data-i18n="sp.how">How it works</h2>
      <ol class="steps">{steps}</ol>
    </div>
  </section>
{extra}
{questions}
{sea_strip()}
{contact(True)}

  <section class="sec sec--line">
    <div class="wrap">
      <h2 style="font-size:clamp(1.6rem,3vw,2.4rem)" data-i18n="sp.more">More services</h2>
      <div class="more">{others}</div>
      <div class="pn">
        <a href="{prev_s["id"]}.html"><small data-i18n="sp.prev">Previous service</small><strong data-s="{prev_s["id"]}|t">{esc(prev_s["en"]["t"])}</strong></a>
        <a href="{next_s["id"]}.html"><small data-i18n="sp.next">Next service</small><strong data-s="{next_s["id"]}|t">{esc(next_s["en"]["t"])}</strong></a>
      </div>
    </div>
  </section>
'''

# ---------------------------------------------------------------- COUNTRY PAGES
def country_main(c):
    cid, en, code = c["id"], c["en"], c["cid"]
    def f(key, tag="span", attrs=""):
        parts = key.split(".")
        value = en[parts[0]] if len(parts) == 1 else en[parts[0]][int(parts[1])]
        return f'<{tag} data-s="{cid}|{key}" {attrs}>{esc(value)}</{tag}>'
    name = {"mm": "Myanmar", "sg": "Singapore", "th": "Thailand"}[code]
    bullets = "".join(f'<li>{CHECK}{f(f"b.{k}")}</li>' for k in range(len(en["b"])))
    cur = "".join(f'<li>{f(f"cur.{k}")}</li>' for k in range(len(en["cur"])))
    meth = ""
    if en.get("meth"):
        meth = '<div class="chipgroup"><h3 data-i18n="cty.meth">Payout methods</h3><ul class="chips">' + "".join(f'<li>{f(f"meth.{k}")}</li>' for k in range(len(en["meth"]))) + '</ul></div>'
    svcs = "".join(f'<a href="../services/{x["id"]}.html"><span class="ico">{svg(ICONS[x["id"]])}</span><span data-s="{x["id"]}|t">{esc(x["en"]["t"])}</span></a>' for x in SERVICES)
    others = "".join(f'''<a class="cty-other" href="{o["slug"]}.html"><span class="cty-other__code" aria-hidden="true">{o["code"]}</span><strong data-s="{o["id"]}|t">{esc(o["en"]["t"])}</strong>{ARROW}</a>''' for o in COUNTRIES if o["id"] != cid)
    end_note = (f'<section class="cty-end"><div class="wrap"><p data-s="{cid}|end">{esc(en["end"])}</p></div></section>' if en.get("end") else "")
    return f'''
  <section class="sp-hero cty-hero">
    <div class="sp-art cty-art" aria-hidden="true">{art.PIN}</div>
    <div class="wrap">
      <nav class="crumbs" aria-label="Breadcrumb">
        <a href="../index.html" data-i18n="crumb.home">Home</a><span aria-hidden="true">/</span>
        <a href="../index.html#markets" data-i18n="cty.crumb">Markets</a><span aria-hidden="true">/</span>
        <span data-i18n="c.{code}">{name}</span>
      </nav>
      <div class="sp-ico cty-code">{c["code"]}</div>
      <h1 data-s="{cid}|t">{esc(en["t"])}</h1>
      <p class="sp-tag" data-s="{cid}|tag">{esc(en["tag"])}</p>
      <div class="sp-hero__cta">
        <a class="btn btn--white" href="{APP_APPLY}"><span data-i18n="nav.apply">Apply</span>{ARROW}</a>
        <a class="btn btn--ghost" href="#contact"><span data-i18n="sp.start">Get started</span></a>
      </div>
    </div>
  </section>

  <section class="sec sec--tint">
    <div class="wrap sp-body">
      <div data-reveal>{f("p", "p", 'class="lead"')}</div>
      <div data-reveal style="--d:.1s">
        <h3 class="sp-list__h" data-i18n="cty.what">What we do here</h3>
        <ul class="sp-list">{bullets}</ul>
      </div>
    </div>
  </section>

  <section class="sec" id="payments">
    <div class="wrap">
      <div class="cty-pay">
        <div data-reveal>
          <p class="service-eyebrow" data-i18n="cty.pay">Payments</p>
          <h2 data-i18n="cty.paywhy">How you get paid</h2>
          {f("pay_p", "p", 'class="lead"')}
          <div class="chipgroup"><h3 data-i18n="cty.cur">Payout currencies</h3><ul class="chips">{cur}</ul></div>
          {meth}
        </div>
      </div>
    </div>
  </section>

  <section class="sec sec--tint">
    <div class="wrap">
      <h2 data-reveal data-i18n="cty.for">Services</h2>
      <div class="cty-svcs" data-reveal>{svcs}</div>
    </div>
  </section>

  <section class="sec sec--tint">
    <div class="wrap">
      <h2 style="font-size:clamp(1.6rem,3vw,2.4rem)" data-reveal data-i18n="cty.others">Other countries</h2>
      <div class="cty-others" data-reveal>{others}</div>
    </div>
  </section>
{sea_strip()}
{contact(True)}
{end_note}
'''

# ---------------------------------------------------------------- WRITE
os.makedirs(f"{OUT}/services", exist_ok=True); os.makedirs(f"{OUT}/assets", exist_ok=True)
for old in os.listdir(f"{OUT}/services"):
    if old.endswith(".html"): os.remove(os.path.join(OUT, "services", old))

def write_once(path, text):
    if not os.path.exists(path):
        open(path, "w", encoding="utf-8").write(text)

home_title = "Eminent Destino | Southeast Asia Creator, Music & B2B Services"
home_desc = "Southeast Asia creator services (Singapore, Myanmar, Thailand and more): YouTube and Facebook monetization, music distribution and publishing, copyright protection, video production, white-label platforms and API services."
open(f"{OUT}/index.html", "w", encoding="utf-8").write(page(home_title, home_desc, "", "home", True, home_main()))

for i, s in enumerate(SERVICES):
    seo = {
        "youtube-mcn": ("YouTube Monetization in Southeast Asia | MCN & CMS — Eminent Destino", "Explore YouTube monetization support across Southeast Asia with Eminent Destino's MCN and CMS: channel review, rights management, Content ID and monthly payments."),
        "facebook": ("Facebook Monetization in Southeast Asia | Page Support — Eminent Destino", "Facebook Page management and monetization support for creators across Southeast Asia. Explore eligibility, copyright support and payout coordination with Eminent Destino."),
        "music-distribution": ("Music Distribution in Southeast Asia | Eminent Destino", "Distribute music from Southeast Asia to global streaming platforms with Eminent Destino. Explore release delivery, rights support and royalty reporting for artists and labels."),
    }
    title, desc = seo.get(s["id"], (f'{s["en"]["t"]} in Southeast Asia | Eminent Destino', f'{s["en"]["tag"]} {s["en"]["p"][:100]}'))
    open(f'{OUT}/services/{s["id"]}.html', "w", encoding="utf-8").write(
        page(title, desc, "../", s["id"], False, service_main(i), s))

open(f"{OUT}/singapore-data-protection.html", "w", encoding="utf-8").write(dp_page())

os.makedirs(f"{OUT}/countries", exist_ok=True)
for old in os.listdir(f"{OUT}/countries"):
    if old.endswith(".html"): os.remove(os.path.join(OUT, "countries", old))
for c in COUNTRIES:
    nm = {"mm": "Myanmar", "sg": "Singapore", "th": "Thailand"}[c["cid"]]
    open(f'{OUT}/countries/{c["slug"]}.html', "w", encoding="utf-8").write(
        page(f"Eminent Destino in {nm} | Creator, Music & B2B Services", c["en"]["tag"] + " " + c["en"]["p"][:110], "../", c["id"], False,
             country_main(c), path=f'/countries/{c["slug"]}.html', svc_pre="../services/"))

urls = [SITE + "/"] + [SITE + "/services/" + s["id"] + ".html" for s in SERVICES] + [SITE + "/countries/" + c["slug"] + ".html" for c in COUNTRIES]
open(f"{OUT}/sitemap.xml", "w", encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{url}</loc></url>\n' for url in urls) + '</urlset>\n')
open(f"{OUT}/robots.txt", "w", encoding="utf-8").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")

write_once(f"{OUT}/assets/README.txt", """ASSETS FOLDER
=============
Put these files here and the website will use them automatically:

  logo.png      Your main logo (PNG with transparent or white background, about 400px wide).
  hero.mp4      Homepage video (H.264 + AAC, ideally under 15 MB).
  hero.webm     Optional. Same video as WebM (smaller in Chrome/Firefox/Android).

If these files are missing, the site falls back to:
  logo   ->  https://storage.jahinmusic.com/2026-09-18%2023.58.40.jpg
  video  ->  https://storage.jahinmusic.com/0717.mp4  then  0717.mov
and finally to a clean EDO wordmark and an animated orange background.

CONVERT YOUR .MOV TO A WEB-FRIENDLY MP4 (works on iPhone, Android, Mac, Windows):

  ffmpeg -i 0717.mov -c:v libx264 -profile:v high -pix_fmt yuv420p -crf 26 -preset slow \\
         -vf "scale='min(1280,iw)':-2" -movflags +faststart -c:a aac -b:a 128k hero.mp4

Optional WebM:

  ffmpeg -i 0717.mov -c:v libvpx-vp9 -crf 34 -b:v 0 -vf "scale='min(1280,iw)':-2" -c:a libopus hero.webm
""")

write_once(f"{OUT}/README.txt", """EMINENT DESTINO WEBSITE
=======================
index.html              Home page            (generated)
services/*.html         10 service pages      (generated)
assets/                 Put logo.png and hero.mp4 here (see assets/README.txt)
src/                    SOURCE: services.json (service text EN+Burmese), style.css, site.js
build.py                Regenerates index.html and services/*.html from src/
CLAUDE.md               Instructions for Claude Code
_headers                Cloudflare Pages cache and security headers
.gitignore              Keeps junk files out of Git

EDIT THE SITE
-------------
Edit files in src/ (never edit the generated HTML by hand), then run:   python3 build.py
Commit everything, including the regenerated HTML. Cloudflare only serves the committed files.

Every page is self-contained (styles and scripts are inside the file). No build step.

DEPLOY: GITHUB + CLOUDFLARE PAGES
---------------------------------
1) Put the files of this folder in the ROOT of a GitHub repository
   (index.html must sit at the top level of the repo, not inside a sub-folder).
2) Cloudflare dashboard > Workers & Pages > Create > Pages > Connect to Git > pick the repo.
3) Build settings:
     Framework preset ........ None
     Build command ........... (leave empty)
     Build output directory .. /        (a single slash, or leave the default)
4) Save and Deploy. Every git push to the main branch redeploys automatically.
5) Custom domain: Pages project > Custom domains > Set up a domain > eminentdestino.com

LIMITS
  Cloudflare Pages: max 25 MiB per file  ->  keep assets/hero.mp4 under 25 MB (aim for 8-15 MB).
  GitHub: max 100 MB per file (warning above 50 MB).

Contact form opens the visitor's email app addressed to info@eminentdestino.com.
Language switch (EN / Burmese) is in the top bar and is remembered.
""")

write_once(f"{OUT}/CLAUDE.md", """# Eminent Destino (EDO) website

Static multi-page site, deployed by Cloudflare Pages straight from this repo (no build step on Cloudflare).

## How it is organised
- `src/services.json`  Text of the 10 service pages, English (`en`) and Burmese (`my`). One source for tiles, pages, footer and the contact form.
- `src/site.js`        All behaviour: EN/Burmese switch (the `MY` object holds Burmese for the static text), hero video loader, logo loader, contact form, API sample.
- `src/style.css`      All styling. Orange #FF6B00 and white. Fully responsive.
- `build.py`           Generates `index.html` and `services/*.html` (each file is self-contained: CSS and JS are inlined).

## Rules
1. Edit `src/` and then run `python3 build.py`. Never hand-edit the generated HTML.
2. Commit the regenerated HTML together with the source change.
3. Every visible string needs an English version and a Burmese version (`data-i18n` key + entry in `MY` in `src/site.js`, or `en`/`my` in `services.json`).
4. Keep every file under 25 MiB (Cloudflare Pages limit). The hero video goes in `assets/hero.mp4` (H.264, aim for 8-15 MB), the logo in `assets/logo.png`.
5. Contact email is `info@eminentdestino.com` (`CONTACT_EMAIL` in `src/site.js`).
6. Do not promise results the company cannot guarantee (AdSense approval, revenue). Keep wording such as "help with" and "competitive".
""")

write_once(f"{OUT}/_headers", """/*
  X-Content-Type-Options: nosniff
  X-Frame-Options: SAMEORIGIN
  Referrer-Policy: strict-origin-when-cross-origin

/assets/*
  Cache-Control: public, max-age=86400

/singapore-data-protection*
  X-Robots-Tag: noindex, nofollow, noarchive
""")

write_once(f"{OUT}/.gitignore", """.DS_Store
Thumbs.db
*.log
node_modules/
*.mov
""")

print("built", len(SERVICES) + 1, "pages")
