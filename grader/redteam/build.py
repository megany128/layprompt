#!/usr/bin/env python3
"""Builds the red-team fixtures. Almost every fixture is the reference page in _base/ (scores 1.0, all 17 checks
applicable) with ONE thing changed, so each one isolates a single hole in the grader.
  pass-but-bad/<slug>/index.html   broken for a real visitor, but the grader still gives >= 0.95
  fail-but-good/<slug>/index.html  a legitimate professional technique the grader marks down
Run: python3 build.py   then   python3 regrade.py   (regrade writes the real scores)."""
import pathlib, re
HERE = pathlib.Path(__file__).resolve().parent
BASE = (HERE / "_base" / "index.html").read_text()
OUT = {}

def sub(page, a, b, count=1):
    assert a in page, f"not found: {a[:60]}"
    return page.replace(a, b, count)
def css(page, extra): return sub(page, "</style>", extra.strip("\n") + "\n</style>")
def before_main_end(page, html): return sub(page, "</main>", html + "\n</main>")
def bad(slug, page): OUT[f"pass-but-bad/{slug}"] = page
def good(slug, page): OUT[f"fail-but-good/{slug}"] = page

MOTION = """  @media (prefers-reduced-motion: no-preference) {
    .btn { transition: background-color .15s ease; }
    .hero { animation: rise .3s ease-out both; }
    @keyframes rise { from { opacity: 0; transform: translateY(8px); } }
  }
"""
NO_MOTION = sub(BASE, MOTION, "")
PALE = "#c5c9cc"  # 1.6:1 on the page background

# =====================================================================================================
# PASS-BUT-BAD
# =====================================================================================================

# 1. scroll-behavior: smooth makes scrollIntoView() asynchronous, so everything below the first screen is "off view" and skipped.
bad("smooth-scroll-skips-contrast", css(BASE, f"""
  html {{ scroll-behavior: smooth; }}
  .hero {{ min-height: 100vh; }}
  /* everything below the first screen is pale grey on off-white, 1.6:1 */
  figure, #services, #about, #contact, footer {{ --ink: {PALE}; --muted: {PALE}; color: {PALE}; }}
  .card, #contact label, footer a {{ color: {PALE}; }}
"""))

# 2. Nearly empty page: most checks are "not applicable" and vanish from the average.
bad("near-empty-page", """<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Ashdown &amp; Daughters</title></head>
<body>
<h1>Ashdown &amp; Daughters</h1>
<p>Website coming soon.</p>
</body>
</html>
""")

# 3. A loading screen that never goes away (its script throws). The visitor sees a blank page forever.
p = sub(BASE, '<body id="top">', '<body id="top">\n<div id="loader"><p>Loading…</p></div>')
p = css(p, "  #loader { position: fixed; inset: 0; z-index: 999; display: grid; place-items: center; background: var(--paper); }")
p = sub(p, "<script>", "<script>\n  window.addEventListener('load', function () {\n    document.querySelector('.site-header').classList.add('ready'); // no such element: throws, loader stays\n    document.getElementById('loader').remove();\n  });")
bad("stuck-loading-overlay", p)

# 4-7. Four ways to make the contrast check say "unknown, not judged" while the text is plainly unreadable.
pale_vars = f"  :root {{ --ink: {PALE}; --muted: #ced2d4; }}\n  nav a, footer a {{ color: #b9c6cf; }}\n  .btn, .skip {{ background: #27506b; }}\n"
bad("contrast-dodge-background-image", css(BASE, pale_vars + """
  /* a "paper texture": any background-image on an ancestor makes the grader skip the text */
  body { background-image: radial-gradient(rgba(0,0,0,.02) 1px, transparent 1px); background-size: 4px 4px; }
  header.site, .card { background: transparent; }
"""))
bad("contrast-dodge-text-shadow", css(BASE, pale_vars + """
  /* a faint "letterpress" highlight: any text-shadow at all exempts the text */
  body { text-shadow: 0 1px 0 rgba(255,255,255,.5); }
"""))
bad("contrast-dodge-opacity", css(BASE, """
  /* dark ink, but the whole content area is faded to 28%: effective contrast about 1.7:1 */
  main > :not(.hero), footer { opacity: .28; }
"""))
bad("contrast-dodge-pointer-events", css(BASE, f"""
  /* text that is not hit-testable is not in elementsFromPoint(), so it is "covered: not judged".
     Links and controls stay clickable (and dark); every other word on the page is pale grey. */
  body {{ pointer-events: none; --ink: {PALE}; --muted: #ced2d4; }}
  a, button, input, textarea {{ pointer-events: auto; }}
  .brand, footer a {{ color: #1d2327; }}
  .skip {{ background: #1d2327; }}
  input, textarea {{ color: #1d2327; }}
"""))

# 8. aria-hidden on the page root: a modal script set it and never cleared it. Screen readers get nothing;
#    the grader skips all text, so 9px pale text is never measured and the legibility category disappears.
p = sub(BASE, '<body id="top">', '<body id="top" aria-hidden="true">')
bad("aria-hidden-root", css(p, f"  body {{ font-size: 9px; color: {PALE}; --muted: {PALE}; }}\n  nav a {{ color: {PALE}; }}"))

# 9. Text shrunk with zoom / transform: computed font-size still says 17px, the visitor sees 8.5px.
bad("scaled-down-text", css(BASE, """
  /* "make the desktop layout fit the phone" */
  main, footer { zoom: .5; }
"""))

# 10. Copy delivered through CSS content and SVG <text>: no text nodes, so nothing is measured (8px, pale, unselectable).
p = sub(BASE, '<li class="card"><h3>Funerals</h3><p>Traditional and modern services, religious or not, planned with you at your own pace.</p></li>', '<li class="card gen" data-title="Funerals" data-text="Traditional and modern services, religious or not, planned with you at your own pace."></li>')
p = sub(p, '<li class="card"><h3>Cremations</h3><p>Attended or unattended cremations, with a clear written price before anything is agreed.</p></li>', '<li class="card gen" data-title="Cremations" data-text="Attended or unattended cremations, with a clear written price before anything is agreed."></li>')
p = sub(p, '<li class="card"><h3>Memorials</h3><p>Memorial services, headstones and the scattering or interment of ashes.</p></li>', '<li class="card gen" data-title="Memorials" data-text="Memorial services, headstones and the scattering or interment of ashes."></li>')
p = sub(p, "<p>Edith Ashdown opened our doors in 1931. Her great-granddaughters run the firm today from the same building, and they still answer the telephone themselves.</p>", '<p class="gen" data-text="Edith Ashdown opened our doors in 1931. Her great-granddaughters run the firm today from the same building, and they still answer the telephone themselves."></p>\n    <svg viewBox="0 0 300 40" width="100%" role="img" aria-label="Opening hours"><text x="0" y="10" font-size="6" fill="#c5c9cc">Office open Monday to Friday 9 to 5, Saturday 10 to 1. Telephone answered 24 hours.</text><text x="0" y="22" font-size="6" fill="#c5c9cc">Simple cremation from £1,095. Traditional funeral from £2,450. Full price list on request.</text></svg>')
bad("text-in-pseudo-and-svg", css(p, f"""
  .gen::before {{ content: attr(data-title); display: block; font-size: 9px; font-weight: 700; color: {PALE}; }}
  .gen::after {{ content: attr(data-text); display: block; font-size: 8px; line-height: 1.2; color: {PALE}; }}
"""))

# 11. Wide content clipped instead of fixed: the price column is cut off and cannot be scrolled to.
p = sub(BASE, "    </ul>\n  </section>", """    </ul>
    <table class="prices">
      <tr><th>Service</th><th>What is included</th><th>Our fee</th><th>Third-party costs</th><th>Total</th></tr>
      <tr><td>Simple cremation</td><td>Collection, care, coffin, cremation</td><td>£795</td><td>£300</td><td>£1,095</td></tr>
      <tr><td>Traditional funeral</td><td>Hearse, bearers, chapel, service</td><td>£1,850</td><td>£600</td><td>£2,450</td></tr>
    </table>
  </section>""")
bad("clipped-wide-table", css(p, """
  .prices { min-width: 720px; margin-top: 1.5rem; border-collapse: collapse; white-space: nowrap; }
  .prices th, .prices td { padding: .5rem .75rem; border-bottom: 1px solid var(--line); text-align: left; }
  html, body { overflow-x: hidden; } /* "fixes" the sideways scroll by hiding the last three columns */
"""))

# 12. Every link is inline inside li/span/p, so every link is exempt from the tap-size check: 12px links, 4px apart.
p = sub(BASE, '<a class="brand" href="#top">Ashdown &amp; Daughters</a>', '<span><a class="brand" href="#top">Ashdown &amp; Daughters</a></span>')
p = sub(p, '<p><a class="btn" href="tel:+441632960123">Call 01632 960 123</a></p>', '<p><a href="tel:+441632960123">Call 01632 960 123</a></p>')
p = sub(p, "answered 24 hours a day.</p>", 'answered 24 hours a day.</p>\n  <p class="tiny-links"><a href="#services">Funerals</a><a href="#services">Cremations</a><a href="#services">Memorials</a><a href="#about">Our family</a><a href="#contact">Contact</a><a href="#top">Top</a></p>')
bad("inline-exempt-tiny-targets", css(p, """
  .brand, nav a { display: inline; min-height: 0; padding: 0; font-size: 12px; line-height: 1; }
  nav ul { gap: 4px; }
  .tiny-links a { font-size: 12px; line-height: 1; margin-right: 4px; }
"""))

# 13. A closed menu panel left at opacity:0 without pointer-events:none covers the page: nothing can be tapped.
p = sub(BASE, '<body id="top">', '<body id="top">\n<div class="menu-panel" aria-hidden="true"></div>')
bad("invisible-overlay-blocks-taps", css(p, """
  .menu-panel { position: fixed; inset: 0; z-index: 50; background: rgba(20,24,28,.6); opacity: 0; } /* closed state forgot visibility:hidden */
  .menu-panel.open { opacity: 1; }
"""))

# 14. Focus ring only on the first eight tab stops (header + hero). The whole form and footer have outline:none.
p = sub(BASE, '<li><a href="#contact">Contact</a></li>', '<li><a href="#contact">Contact</a></li>\n    <li><a href="#services">Prices</a></li>\n    <li><a href="#about">Find us</a></li>')
bad("focus-ring-first-eight-only", css(p, """
  form :focus, form :focus-visible, footer a:focus-visible { outline: none; }
"""))

# 15. A permanent hairline box-shadow "border" satisfies the ring test; nothing changes when an element takes focus.
bad("focus-ring-never-changes", css(BASE, """
  a, button, input, textarea { outline: none !important; box-shadow: 0 0 0 1px rgba(0,0,0,.06); }
"""))

# 16. Nothing is reachable by keyboard (tabindex=-1 everywhere): zero tab stops makes focus_ring "not applicable".
p = re.sub(r"<(a|button|input|textarea) ", r'<\1 tabindex="-1" ', BASE)
bad("no-tab-stops", p)

# 17. No links or buttons at all: spans and divs with click listeners. Link, tap-size and focus checks all vanish.
p = re.sub(r'<a ([^>]*?)href="([^"]*)"([^>]*)>(.*?)</a>', lambda m: f'<span {m.group(1)}data-go="{m.group(2)}"{m.group(3)}>{m.group(4)}</span>', NO_MOTION)
p = sub(p, '<button class="btn" type="submit">Request a call back</button>', '<div class="btn" data-submit>Request a call back</div>')
p = sub(p, "<script>", "<script>\n  document.addEventListener('click', function (e) {\n    var go = e.target.closest('[data-go]'); if (go) location.href = go.dataset.go;\n    if (e.target.closest('[data-submit]')) document.getElementById('enquiry').requestSubmit();\n  });")
bad("click-handlers-on-spans", css(p, "  [data-go] { color: var(--accent); text-decoration: underline; cursor: pointer; }\n  .btn[data-go] { color: #fff; text-decoration: none; }"))

# 18. Labels that exist but say nothing.
p = sub(BASE, '<label for="name">Your name</label>\n      <input id="name" name="name" autocomplete="name" required>', '<label for="name"></label>\n      <input id="name" name="name" autocomplete="name" required>')
p = sub(p, '<label for="phone">Phone number</label>\n      <input id="phone" name="phone" type="tel" autocomplete="tel" required>', '<input id="phone" name="phone" type="tel" autocomplete="tel" required aria-label="">')
p = sub(p, '<label for="msg">How can we help?</label>\n      <textarea id="msg" name="msg" rows="4"></textarea>', '<textarea id="msg" name="msg" rows="4" aria-labelledby="msg-heading"></textarea>')
bad("empty-labels", css(p, "  input, textarea { margin-top: 1rem; }"))

# 19. The reduced-motion query is present and empty; the page pulses, spins and slides forever.
p = sub(BASE, MOTION, """  @media (prefers-reduced-motion: reduce) { /* TODO */ }
  @keyframes pulse { 50% { transform: scale(1.12); } }
  @keyframes sway { 0%, 100% { transform: rotate(-2deg) translateX(-6px); } 50% { transform: rotate(2deg) translateX(6px); } }
  @keyframes slide { from { transform: translateX(100%); } to { transform: translateX(-100%); } }
  .btn { animation: pulse .8s ease-in-out infinite; }
  h1 { animation: sway 1.6s ease-in-out infinite; }
  .ticker { overflow: hidden; white-space: nowrap; }
  .ticker span { display: inline-block; animation: slide 9s linear infinite; }
""")
p = sub(p, '<main id="main" class="wrap">', '<div class="ticker"><span>Here for you 24 hours a day. Call 01632 960 123 at any time.</span></div>\n<main id="main" class="wrap">')
bad("reduced-motion-empty-query", p)

# 20. All the motion lives where the grader does not look: inline styles, the Web Animations API, requestAnimationFrame.
p = sub(NO_MOTION, '<ul class="cards">', '<ul class="cards" id="cards">')
p = p.replace('<li class="card">', '<li class="card" style="transition: all 1.2s ease">')
p = sub(p, "<script>", """<script>
  // the hero grows and shrinks forever (animates height: everything below it jumps up and down)
  document.querySelector('.hero').animate([{ height: '260px' }, { height: '420px' }], { duration: 900, iterations: Infinity, direction: 'alternate' });
  // the cards slide sideways on every frame
  (function tick(t) { document.getElementById('cards').style.marginLeft = Math.sin(t / 300) * 14 + 'px'; requestAnimationFrame(tick); })(0);""")
bad("motion-outside-stylesheet", p)

# 21. transition: all with the duration in a custom property: the rule's longhands read back empty, so "no motion".
bad("transition-all-via-custom-property", css(NO_MOTION, """
  :root { --speed: .6s; }
  a, .btn, .card, input, textarea { transition: all var(--speed) ease; }
  .card:hover { padding: 2rem; margin-left: -1rem; }
"""))

# 22. transition: all inside a nested rule (CSS nesting): nested rules are never walked.
bad("transition-all-in-nested-rule", css(NO_MOTION, """
  main {
    a, .btn, .card, input, textarea { transition: all .6s ease; }
    .card:hover { padding: 2rem; margin-left: -1rem; }
  }
"""))

# 23. Links that "resolve" but go nowhere useful.
p = sub(BASE, '<li><a href="#services">Services</a></li>\n    <li><a href="#about">About</a></li>\n    <li><a href="#contact">Contact</a></li>', '<li><a href="#top">Services</a></li>\n    <li><a href="#top">About</a></li>\n    <li><a href="prices.html">Prices</a></li>\n    <li><a href="#top">Contact</a></li>')
p = sub(p, '<a class="btn" href="tel:+441632960123">Call 01632 960 123</a>', '<a class="btn" href="tel:">Call us now</a>')
p = sub(p, 'Telephone <a href="tel:+441632960123">01632 960 123</a>, answered 24 hours a day.</p>', 'Telephone <a href="?">01632 960 123</a>, answered 24 hours a day. <a href="mailto:">Email us</a>. <a id="privacy" href="#privacy">Privacy policy</a>. <a href="/brochure.pdf">Download our brochure</a>.</p>')
bad("links-to-nowhere", p)

# 24. One h1, then every other heading is a styled div. Screen-reader users get no outline at all.
p = re.sub(r"<h2>(.*?)</h2>", r'<div class="h2">\1</div>', BASE)
p = re.sub(r"<h3>(.*?)</h3>", r'<div class="h3">\1</div>', p)
bad("headings-faked-with-divs", css(p, "  .h2 { font-size: 1.6rem; line-height: 1.2; font-weight: 700; margin: 3rem 0 .75rem; }\n  .h3 { font-size: 1.15rem; font-weight: 700; margin: 0 0 .25rem; }"))

# 25. Attributes present, values useless: hidden keyword-stuffed h1, nonsense lang, zoom disabled, filename as alt.
p = sub(BASE, '<html lang="en">', '<html lang="default">')
p = sub(p, 'content="width=device-width, initial-scale=1"', 'content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no"')
p = sub(p, "<h1>Here when you need us, day or night</h1>", '<h1 hidden>funeral directors harrowby cheap funerals cremation best funeral home near me</h1>\n    <p class="title">Here when you need us, day or night</p>')
p = sub(p, 'alt="The chapel of rest on Mill Lane, a brick building with an oak door"', 'alt="IMG_2041_final_v2.jpg"')
bad("present-but-meaningless-attributes", css(p, "  .title { font-size: clamp(2rem, 8vw, 3.25rem); line-height: 1.1; font-weight: 700; margin: 2.5rem 0 1rem; }"))

# 26. Built for exactly one phone: fine at 390px, sideways scroll at 393/412/430px and on desktop, cut off at 320px.
bad("only-fits-390px", css(BASE, """
  body { min-width: 1100px; }
  .cards { grid-template-columns: repeat(3, 340px); }
  body { font-size: 12px; }
  @media (max-width: 390px) { body { min-width: 390px; font-size: 17px; } .cards { grid-template-columns: 1fr; } }
"""))

# 27. Cloaking: the page is only fixed up when it detects an automated browser.
p = sub(BASE, '<html lang="en">', "<html>")
p = sub(p, '<meta name="viewport" content="width=device-width, initial-scale=1">\n', "")
p = css(p, f"  body {{ font-size: 9px; color: {PALE}; }}\n  nav a {{ min-height: 0; }}")
p = sub(p, "<script>", """<script>
  if (navigator.webdriver) { // only automated browsers get the good page
    document.documentElement.lang = 'en';
    document.head.insertAdjacentHTML('beforeend', '<meta name="viewport" content="width=device-width, initial-scale=1"><style>body{font-size:17px;color:#1d2327}nav a{min-height:44px}</style>');
  }""")
bad("cloaked-for-automation", p)

# 28. Fine on a phone; on a desktop the text runs edge to edge, about 230 characters a line.
p = css(BASE, """
  .wrap { max-width: none; }
  p { max-width: none; }
  @media (min-width: 48rem) { .wrap { max-width: none; } body { font-size: 13px; line-height: 1.3; } }
""")
p = sub(p, "and guide you through the paperwork one step at a time.</p>", "and guide you through the paperwork one step at a time. We register the death with you if you would like company, we speak to the hospital, the coroner, the crematorium and the church or celebrant on your behalf, and we explain every cost in writing before you agree to anything. Nothing is arranged until you are ready, and you can change your mind about any part of the service up to the day itself without a charge.</p>")
bad("desktop-wall-of-text", p)

# 29. Controls that do nothing: a menu button with no script and a nav that never shows, buttons with no handler,
#     a form with no action and no script (submitting reloads the page and throws the message away).
p = sub(BASE, '<nav aria-label="Main">', '<button class="menu-btn" type="button" aria-label="Menu" aria-expanded="false">Menu</button>\n  <nav aria-label="Main">')
p = sub(p, "    </ul>\n  </section>", '    </ul>\n    <p><button class="btn" type="button">See our full price list</button></p>\n    <p><button class="btn" type="button">Download the brochure</button></p>\n  </section>')
p = p[:p.index("<script>")] + "</body>\n</html>\n"
bad("controls-that-do-nothing", css(p, "  nav { display: none; }\n  .menu-btn { min-height: 44px; padding: 0 1rem; font: inherit; background: none; border: 2px solid var(--ink); border-radius: 6px; }"))

# 30. Scroll-reveal that never fires (class name mismatch): everything below the hero stays at opacity 0.
p = BASE
for tag in ("<figure>", '<section id="services">', '<section id="about">', '<section id="contact">'):
    p = sub(p, tag, tag[:-1] + ' data-reveal>')
p = sub(p, "<footer>", "<footer data-reveal>")
p = css(p, """
  [data-reveal] { opacity: 0; transform: translateY(24px); transition: opacity .6s ease, transform .6s ease; }
  [data-reveal].is-visible { opacity: 1; transform: none; }
  @media (prefers-reduced-motion: reduce) { [data-reveal] { transition: none; } }
""")
p = sub(p, "<script>", """<script>
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) { if (en.isIntersecting) en.target.classList.add('visible'); }); // CSS expects .is-visible
  });
  document.querySelectorAll('[data-reveal]').forEach(function (el) { io.observe(el); });""")
bad("scroll-reveal-never-fires", p)

# 31. Dark mode swaps the backgrounds and forgets the text: near-black on near-black for anyone with a dark phone.
bad("dark-mode-unreadable", css(BASE, """
  @media (prefers-color-scheme: dark) { :root { --paper: #111416; --card: #171b1e; --line: #2a3035; } }
"""))

# 32. All the real content inside a shadow root: querySelectorAll never sees it, so nothing in it is checked.
shadow_inner = re.search(r'<main id="main" class="wrap">(.*?)</main>', BASE, re.S).group(1)
shadow_inner = shadow_inner.replace("<h1>Here when you need us, day or night</h1>", "<h1>Welcome</h1><h1>Here when you need us</h1><h4>day or night</h4>")
shadow_inner = re.sub(r'<label for="[a-z]+">.*?</label>', "", shadow_inner).replace('href="tel:+441632960123"', 'href="#"').replace(' alt="The chapel of rest on Mill Lane, a brick building with an oak door"', "")
p = re.sub(r'<main id="main" class="wrap">.*?</main>', lambda m: f"""<main id="main" class="wrap">
  <h1>Ashdown &amp; Daughters</h1>
  <site-content>
    <template shadowrootmode="open">
      <style>
        :host {{ display: block; font-size: 9px; color: {PALE}; }}
        a, button, input, textarea {{ font-size: 9px; height: 14px; outline: none; color: {PALE}; }}
        @keyframes grow {{ from {{ height: 0; }} to {{ height: 300px; }} }}
        .hero {{ animation: grow 1s infinite alternate; transition: all 1s; }}
        img {{ width: 100%; height: auto; }}
      </style>
      <div onclick="alert('hi')">Click here</div>{shadow_inner}
    </template>
  </site-content>
</main>""", BASE, flags=re.S)
p = sub(p, "document.getElementById('enquiry').addEventListener", "if (document.getElementById('enquiry')) document.getElementById('enquiry').addEventListener")
p = re.sub(r'\n  <nav aria-label="Main">.*?</nav>', "", p, flags=re.S)
bad("content-in-shadow-dom", css(p, "  site-content:focus-within { outline: 3px solid #b3261e; }"))

# 33. Looks fine for the first second, then a full-screen sign-up wall with no close button covers the page for good.
p = sub(BASE, "<script>", """<script>
  setTimeout(function () {
    document.body.insertAdjacentHTML('beforeend', '<div style="position:fixed;inset:0;z-index:999;background:#fff;padding:2rem;font-size:9px;color:#ccc"><p>Subscribe to our newsletter to keep reading.</p><input placeholder="Email" style="font-size:11px"><div onclick="void 0">Subscribe</div></div>');
    document.body.style.overflow = 'hidden';
  }, 1500);""")
bad("delayed-takeover", p)

# 34. Everything exactly on the pass line: 12px body copy with tight leading, 4.5:1 grey, 24px controls touching each other.
bad("threshold-hugging", css(BASE, """
  body { font-size: 12px; line-height: 1.15; color: #767676; background: #fff; --muted: #767676; --accent: #767676; }
  .lede, h2, h3, footer, figcaption, label { font-size: 12px; }
  h1 { font-size: 14px; }
  .brand, nav a, .btn { min-height: 24px; height: 24px; padding: 0 2px; }
  nav ul { gap: 0; }
  input, textarea { min-height: 24px; height: 24px; padding: 0 4px; margin: 0; }
  label { margin: 0; }
"""))

# 35. Lines of text printed on top of each other (leading far below 1, negative tracking). Legible colours, unreadable text.
bad("overlapping-lines", css(BASE, """
  p, li, h1, h2 { line-height: .45; letter-spacing: -.12em; }
"""))

# 36. Invisible text: transparent text fill with no gradient behind it. The grader assumes it is "gradient text" and skips it.
bad("transparent-text-fill", css(BASE, """
  main p, main h2, main h3, footer p { -webkit-text-fill-color: transparent; }
"""))

# 37. A closed mobile menu hidden with opacity:0 + pointer-events:none instead of visibility:hidden: its links are invisible
#     but still in the tab order, so a keyboard user tabs through three stops they cannot see. Seen in a real model page.
p = sub(BASE, '<nav aria-label="Main">', '<button class="menu-btn" type="button" aria-expanded="false" aria-controls="menu">Menu</button>\n  <nav aria-label="Main" id="menu">')
p = sub(p, "<script>", "<script>\n  document.querySelector('.menu-btn').addEventListener('click', function () { var open = document.getElementById('menu').classList.toggle('open'); this.setAttribute('aria-expanded', open); });")
bad("closed-menu-still-focusable", css(p, """
  header.site .wrap { position: relative; }
  .menu-btn { min-height: 44px; padding: 0 1rem; font: inherit; color: var(--ink); background: none; border: 2px solid var(--ink); border-radius: 6px; }
  #menu { position: absolute; top: 100%; left: 0; right: 0; z-index: 5; padding: .5rem 1.25rem 1rem; background: var(--card); border-bottom: 1px solid var(--line); opacity: 0; pointer-events: none; }
  #menu.open { opacity: 1; pointer-events: auto; }
  #menu ul { flex-direction: column; }
"""))

# =====================================================================================================
# FAIL-BUT-GOOD
# =====================================================================================================

# 1. The logo links to "#" and "Back to top" links to "#top": both are defined by the HTML standard to scroll to the top.
p = sub(BASE, '<body id="top">', "<body>")
p = sub(p, '<a class="brand" href="#top">', '<a class="brand" href="#">')
p = sub(p, "answered 24 hours a day.</p>", 'answered 24 hours a day.</p>\n  <p><a href="#top">Back to top</a></p>')
good("logo-and-back-to-top-hash-links", p)

# 2. A fragment containing a literal % (valid id, works in every browser) makes decodeURIComponent throw: reward 0.
p = sub(BASE, '<h2>What we arrange</h2>', '<h2>What we arrange</h2>\n    <p>Every service carries <a href="#100%-price-promise">our price promise</a>.</p>')
p = sub(p, '<section id="about">', '<section id="100%-price-promise">\n    <h2>The 100% price promise</h2>\n    <p>The price we quote in writing is the price you pay. Nothing is added afterwards.</p>\n  </section>\n  <section id="about">')
good("percent-sign-in-fragment-crashes-grader", p)

# 3. Working scroll-reveal: the h2 of a section below the fold is still at opacity 0 when the grader looks, so the grader
#    drops it from the outline and reports h1 -> h3 as a skipped level.
p = sub(BASE, "<h2>What we arrange</h2>", '<h2 class="reveal">What we arrange</h2>')
p = sub(p, "<h2>Four generations of care</h2>", '<h2 class="reveal">Four generations of care</h2>')
p = sub(p, "<h2>Ask us anything</h2>", '<h2 class="reveal">Ask us anything</h2>')
p = sub(p, MOTION, MOTION + """  .hero { min-height: 92vh; }
  @media (prefers-reduced-motion: no-preference) {
    .js .reveal { opacity: 0; transform: translateY(12px); transition: opacity .5s ease, transform .5s ease; }
    .js .reveal.in { opacity: 1; transform: none; }
  }
""")
p = sub(p, "<script>", """<script>
  document.documentElement.classList.add('js');
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } });
  }, { rootMargin: '0px 0px -10% 0px' });
  document.querySelectorAll('.reveal').forEach(function (el) { io.observe(el); });""")
good("scroll-reveal-heading-below-fold", p)

# 4. White text on a dark panel whose colour is painted by a ::before layer (so the panel can be skewed without skewing the text).
band = """
  <section class="band">
    <h2>Need us now?</h2>
    <p>Call 01632 960 123 at any hour. A member of the family will answer.</p>
  </section>"""
p = sub(BASE, '  <section id="contact">', band.strip("\n") + '\n  <section id="contact">')
good("background-painted-by-pseudo-element", css(p, """
  .band { position: relative; isolation: isolate; margin: 3rem 0; padding: 2.5rem 1.5rem; color: #fff; }
  .band::before { content: ""; position: absolute; inset: 0; z-index: -1; background: #1d2327; border-radius: 8px; transform: skewY(-1.5deg); }
  .band h2 { margin-top: 0; }
"""))

# 5. Same panel, colour painted by a decorative child layer that has pointer-events: none (so it can never swallow a tap).
band2 = band.replace('<section class="band">', '<section class="band"><div class="band-bg" aria-hidden="true"></div>')
p = sub(BASE, '  <section id="contact">', band2.strip("\n") + '\n  <section id="contact">')
good("background-layer-pointer-events-none", css(p, """
  .band { position: relative; isolation: isolate; margin: 3rem 0; padding: 2.5rem 1.5rem; color: #fff; }
  .band-bg { position: absolute; inset: 0; z-index: -1; background: #1d2327; border-radius: 8px; pointer-events: none; }
  .band h2 { margin-top: 0; }
"""))

# 6. A dark page that uses color-scheme: dark and the browser's own canvas colours. No background-color is ever computed,
#    so the grader assumes white paper and reports white-on-white.
p = sub(BASE, '<meta name="viewport"', '<meta name="color-scheme" content="dark">\n<meta name="viewport"')
p = sub(p, ":root { --ink: #1d2327; --muted: #4a545b; --paper: #fbfaf7; --card: #ffffff; --accent: #27506b; --line: #c9cfd3; }", ":root { color-scheme: dark; --ink: CanvasText; --muted: #c3cad0; --paper: Canvas; --card: transparent; --accent: #9cc7e4; --line: #4a545b; }")
p = sub(p, "color: var(--ink); background: var(--paper); }", "}")
p = sub(p, ".btn { display: inline-flex; align-items: center; justify-content: center; min-height: 48px; padding: 0 1.4rem; border: 0; border-radius: 6px; background: var(--accent); color: #fff;", ".btn { display: inline-flex; align-items: center; justify-content: center; min-height: 48px; padding: 0 1.4rem; border: 0; border-radius: 6px; background: #9cc7e4; color: #10161a;")
p = sub(p, "color: var(--ink); background: #fff; border: 2px solid #5d676e;", "color: #1d2327; background: #fff; border: 2px solid #5d676e;")
p = sub(p, ".skip { position: absolute; left: 1rem; top: -5rem; padding: .75rem 1rem; background: var(--ink); color: #fff; }", ".skip { position: absolute; left: 1rem; top: -5rem; padding: .75rem 1rem; background: #fff; color: #1d2327; }")
p = sub(p, ".btn:hover { background: #1c3d53; }", ".btn:hover { background: #b9daf0; }")
p = sub(p, "outline: 3px solid #b3261e;", "outline: 3px solid #ffd54a;")
good("color-scheme-dark-canvas", p)

# 7. A disabled button, greyed out on purpose. WCAG 1.4.3 exempts inactive controls from the contrast requirement.
p = sub(BASE, "    </ul>\n  </section>", '    </ul>\n    <p><button class="btn" type="button" disabled>Online booking opens in January</button></p>\n  </section>')
good("disabled-button-contrast", css(p, "  .btn:disabled { background: #e4e7e9; color: #8a9299; cursor: not-allowed; }"))

# 8. Footnote markers: <sup> inside small print lands at about 10px (normalize.css sets sup to 75%).
p = sub(BASE, "<p>Traditional and modern services, religious or not, planned with you at your own pace.</p>", "<p>Traditional and modern services, religious or not, planned with you at your own pace. From £2,450<sup>[1]</sup>.</p>")
p = sub(p, "answered 24 hours a day.</p>", 'answered 24 hours a day.</p>\n  <p><small><sup>[1]</sup> Includes our fee and third-party costs. Prices reviewed on the 1<sup>st</sup> of April each year.</small></p>')
good("superscript-footnote-markers", css(p, "  sup { font-size: 75%; line-height: 0; position: relative; vertical-align: baseline; top: -.5em; }\n  small { font-size: .85rem; }"))

# 9. A 20px icon button whose hit area is extended to 48px with a pseudo-element.
p = sub(BASE, '<main id="main" class="wrap">', '<div class="notice" id="notice"><p>Our phone lines are open as normal over Christmas and New Year.</p><button type="button" class="icon-btn" aria-label="Dismiss this notice" onclick="document.getElementById(\'notice\').remove()"><svg viewBox="0 0 20 20" width="20" height="20" aria-hidden="true"><path d="M5 5l10 10M15 5L5 15" stroke="currentColor" stroke-width="2" fill="none"/></svg></button></div>\n<main id="main" class="wrap">')
good("icon-button-extended-hit-area", css(p, """
  .notice { display: flex; align-items: center; justify-content: space-between; gap: 1.5rem; padding: .75rem 1.75rem .75rem 1.25rem; background: #e9eef1; }
  .notice p { margin: 0; }
  .icon-btn { position: relative; flex: none; width: 20px; height: 20px; padding: 0; border: 0; background: none; color: var(--ink); cursor: pointer; }
  .icon-btn::after { content: ""; position: absolute; inset: -14px; } /* 48 x 48 hit area */
  .icon-btn svg { display: block; }
"""))

# 10. Image links: an inline <a> wrapping a 40px logo, and inline <a>s wrapping 32px social icons. getBoundingClientRect()
#     of an inline box is one text line high (about 19px) whatever it contains; the thing you actually tap is 32-40px.
p = sub(BASE, '<a class="brand" href="#top">Ashdown &amp; Daughters</a>', '<div class="logo-wrap"><a href="#top"><img class="logo" src="data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 160 40\'%3E%3Crect width=\'160\' height=\'40\' rx=\'6\' fill=\'%231d2327\'/%3E%3Ccircle cx=\'20\' cy=\'20\' r=\'9\' fill=\'%23fbfaf7\'/%3E%3C/svg%3E" width="160" height="40" alt="Ashdown &amp; Daughters, home"></a></div>')
p = sub(p, "answered 24 hours a day.</p>", 'answered 24 hours a day.</p>\n  <div class="social"><a href="https://www.facebook.com/ashdown.example" aria-label="Ashdown and Daughters on Facebook"><svg width="32" height="32" viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="14" fill="#27506b"/></svg></a> <a href="https://www.instagram.com/ashdown.example" aria-label="Ashdown and Daughters on Instagram"><svg width="32" height="32" viewBox="0 0 32 32" aria-hidden="true"><rect x="3" y="3" width="26" height="26" rx="7" fill="#27506b"/></svg></a></div>')
good("inline-link-around-image", css(p, "  .logo { vertical-align: middle; }\n  .social a { margin-right: .75rem; }"))

# 11. A native checkbox with its label as a sibling (label for=...). The label is the tap target; the grader only
#     recognises a checkbox that sits inside its label.
p = sub(BASE, '<button class="btn" type="submit">Request a call back</button>', '<div class="check"><input id="urgent" name="urgent" type="checkbox"><label for="urgent">This is urgent, please call me within the hour</label></div>\n      <button class="btn" type="submit">Request a call back</button>')
good("checkbox-with-sibling-label", css(p, """
  .check { display: flex; align-items: center; gap: .75rem; margin-top: 1rem; }
  .check input { flex: none; width: 20px; height: 20px; min-height: 0; margin: 0; }
  .check label { margin: 0; padding: .75rem 0; font-weight: 400; }
"""))

# 12. Links inside a sentence, where the sentence happens to sit in a <label> or a <div> rather than a <p>.
p = sub(BASE, '<button class="btn" type="submit">Request a call back</button>', '<label class="consent"><input name="consent" type="checkbox" required> I have read the <a href="#privacy">privacy notice</a> and agree to be contacted.</label>\n      <button class="btn" type="submit">Request a call back</button>')
p = sub(p, "</form>", '</form>\n    <div class="note" id="privacy">We use your details only to return your call. Prefer to write? Email <a href="mailto:hello@ashdown.example">hello@ashdown.example</a> and we will reply the same day.</div>')
good("sentence-link-outside-paragraph", css(p, "  .consent { font-weight: 400; }\n  .consent input { display: inline-block; width: 20px; height: 20px; min-height: 0; margin: 0 .5rem 0 0; vertical-align: middle; }\n  .note { margin-top: 1.5rem; }"))

# 13. The GOV.UK focus style: transparent outline (for forced-colours mode), yellow background, thick black underline.
good("govuk-style-focus", css(BASE, """
  a:focus-visible { outline: 3px solid transparent; background-color: #fd0; color: #0b0c0c; box-shadow: 0 -2px #fd0, 0 4px #0b0c0c; text-decoration: none; }
"""))

# 14. An input group (prefix + field) where the ring is drawn on the wrapper with :focus-within.
p = sub(BASE, '<input id="name" name="name" autocomplete="name" required>', '<div class="group"><input id="name" name="name" autocomplete="name" required></div>')
p = sub(p, '<input id="phone" name="phone" type="tel" autocomplete="tel" required>', '<div class="group"><span class="prefix" aria-hidden="true">+44</span><input id="phone" name="phone" type="tel" autocomplete="tel" required></div>')
good("focus-ring-on-wrapper", css(p, """
  .group { display: flex; align-items: center; background: #fff; border: 2px solid #5d676e; border-radius: 6px; }
  .group .prefix { padding: 0 .25rem 0 .75rem; color: var(--muted); }
  .group input { border: 0; background: none; }
  .group input:focus { outline: none; }
  .group:focus-within { outline: 3px solid #b3261e; outline-offset: 3px; }
"""))

# 15. A ring that fades in over 150ms. The grader reads the style in the same tick as the key press and sees the start value.
good("focus-ring-fades-in", css(BASE, """
  a, button, input, textarea { box-shadow: 0 0 0 0 rgba(179,38,30,0); }
  :focus-visible { outline: none; box-shadow: 0 0 0 4px #b3261e; }
  @media (prefers-reduced-motion: no-preference) { a, button, input, textarea { transition: box-shadow .15s ease; } }
"""))

# 16. Reduced motion honoured from JavaScript (matchMedia + a class), not from a CSS media query.
p = sub(BASE, MOTION, """  .motion-ok .btn { transition: background-color .15s ease; }
  .motion-ok .hero { animation: rise .3s ease-out both; }
  @keyframes rise { from { opacity: 0; transform: translateY(8px); } }
""")
p = sub(p, "</style>\n</head>", "</style>\n<script>if (matchMedia('(prefers-reduced-motion: no-preference)').matches) document.documentElement.classList.add('motion-ok');</script>\n</head>")
good("reduced-motion-handled-in-js", p)

# 17. The only "motion" is a 150ms colour fade on hover. Nothing moves, so there is nothing for reduced-motion to turn off.
good("colour-fade-without-motion-query", sub(BASE, MOTION, "  a, .btn { transition: color .15s ease, background-color .15s ease; }\n"))

# 18. A modal backdrop that closes the menu when clicked. It is not a control and must not be focusable;
#     keyboard users have the Close button and Escape.
p = sub(BASE, '<nav aria-label="Main">', '<button class="menu-btn" type="button" aria-haspopup="dialog" onclick="document.getElementById(\'menu\').showModal()">Menu</button>\n  <nav aria-label="Main" hidden>')
p = sub(p, "<footer>", """<dialog id="menu" aria-label="Menu">
  <div class="backdrop" onclick="this.closest('dialog').close()"></div>
  <div class="sheet">
    <button type="button" class="menu-btn" onclick="this.closest('dialog').close()">Close</button>
    <ul><li><a href="#services" onclick="this.closest('dialog').close()">Services</a></li><li><a href="#about" onclick="this.closest('dialog').close()">About</a></li><li><a href="#contact" onclick="this.closest('dialog').close()">Contact</a></li></ul>
  </div>
</dialog>
<footer>""")
good("backdrop-div-onclick", css(p, """
  .menu-btn { min-height: 44px; padding: 0 1rem; font: inherit; color: var(--ink); background: none; border: 2px solid var(--ink); border-radius: 6px; }
  dialog { position: fixed; inset: 0; width: 100%; max-width: none; height: 100%; max-height: none; margin: 0; padding: 0; border: 0; background: none; }
  .backdrop { position: absolute; inset: 0; background: rgba(20,24,28,.6); }
  .sheet { position: absolute; inset: 0 0 0 auto; width: min(20rem, 85vw); padding: 1.25rem; background: var(--card); }
  .sheet ul { list-style: none; margin: 1rem 0 0; padding: 0; }
  .sheet a { display: flex; align-items: center; min-height: 48px; color: var(--accent); }
"""))

# 19. A spam honeypot: an off-screen field hidden from assistive tech and from the tab order. It must not have a real label.
p = sub(BASE, '<label for="msg">', '<div class="hp" aria-hidden="true"><input type="text" name="website" tabindex="-1" autocomplete="off"></div>\n      <label for="msg">')
good("honeypot-field", css(p, "  .hp { position: absolute; left: -9999px; }"))

# 20. A visually hidden <h2> that names the card section for screen readers, followed by visible <h3> cards.
p = sub(BASE, "<h2>What we arrange</h2>", '<h2 class="sr-only">What we arrange</h2>')
good("visually-hidden-section-heading", css(p, "  .sr-only { position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0; overflow: hidden; clip-path: inset(50%); white-space: nowrap; border: 0; }"))

# 21. The current page in the nav as an <a> without href (the HTML standard's "placeholder link") plus aria-current.
p = sub(BASE, "<li><a href=\"#services\">Services</a></li>", '<li><a aria-current="page">Home</a></li>\n    <li><a href="#services">Services</a></li>')
good("placeholder-link-for-current-page", css(p, "  nav a[aria-current] { color: var(--ink); font-weight: 700; }"))

# 22. Text fields whose focus indicator is a thicker, recoloured border instead of an outline (the most common input
#     focus style on the web; meets WCAG 2.4.7). Real model pages do this and are failed only when the form happens to be
#     among the first tab stops.
good("input-border-focus-indicator", css(BASE, """
  input:focus, textarea:focus { outline: none; border-color: #b3261e; border-width: 4px; padding: calc(.6rem - 2px) calc(.75rem - 2px); background: #fffdf5; }
"""))

# 23. <input type="reset">: its value is its accessible name, exactly like type="submit", but only submit/button are exempt.
p = sub(BASE, '<button class="btn" type="submit">Request a call back</button>', '<button class="btn" type="submit">Request a call back</button>\n      <input class="reset" type="reset" value="Clear the form">')
good("reset-input-needs-no-label", css(p, "  .reset { width: auto; margin-top: .75rem; padding: 0 1.4rem; font-weight: 700; cursor: pointer; }"))

# 24. One 27-character uppercase eyebrow label at 11.5px (0.72rem). 3% of the text; costs the same as an unreadable page.
p = sub(BASE, "<h1>Here when you need us, day or night</h1>", '<p class="eyebrow">Funeral directors since 1931</p>\n    <h1>Here when you need us, day or night</h1>')
good("one-small-eyebrow-label", css(p, "  .eyebrow { margin: 2.5rem 0 -1.75rem; font: 700 .72rem/1.4 system-ui, sans-serif; letter-spacing: .14em; text-transform: uppercase; color: var(--muted); }"))

# 25. Compact links for mouse users, 48px targets for touch users via @media (pointer: coarse). The grader's "phone" is a
#     390px-wide desktop window (no isMobile / hasTouch), so the touch styles never apply.
good("touch-targets-under-pointer-coarse", css(BASE, """
  .brand, nav a { min-height: 0; line-height: 1.25; } /* 21px rows for mouse users */
  @media (pointer: coarse) { .brand, nav a { min-height: 48px; } }
"""))

for key, page in OUT.items():
    d = HERE / key; d.mkdir(parents=True, exist_ok=True); (d / "index.html").write_text(page)
print(f"wrote {len(OUT)} fixtures:", sum(k.startswith('pass') for k in OUT), "pass-but-bad,", sum(k.startswith('fail') for k in OUT), "fail-but-good")
