#!/usr/bin/env python3
"""Grader self-test. Takes the reference page (scores 1.0) and breaks it one way at a time; each broken twin
must fail exactly the check it targets and nothing else. Run: python3 grader/selftest/run.py
(needs `npm i playwright` in grader/, or PLAIN_ASK_NODE_DIR pointing at a folder with playwright installed)"""
import json, os, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parents[2]
NODE_DIR = pathlib.Path(os.environ.get("PLAIN_ASK_NODE_DIR", ROOT / "grader"))
base = (ROOT / "oracle" / "index.html").read_text().replace("__NAME__", "Test & Co").replace("__BLURB__", "We make a thing for people who need the thing, and we have done so for years.")
def sub(a, b):
    assert a in base, a
    return base.replace(a, b)
BTN = ".button { display: inline-block; min-height: 48px; padding: 12px 22px; border-radius: 8px; background: var(--accent); color: #ffffff;"
TWINS = {  # name -> (broken page, the one check that must fail)
    # legibility
    "low_contrast_text": (sub("--ink: #1b1b1f;", "--ink: #9a9aa2;"), "contrast_aa"),
    "low_contrast_button": (sub(BTN, BTN.replace("var(--accent); color", "#ff6b9d; color")), "contrast_aa"),
    "tiny_label": (sub("<footer><p>", '<footer><p style="font-size:10px">'), "no_tiny_text"),
    "text_cut_off_by_its_box": (sub("<footer><p>", '<footer><p style="width:9em;white-space:nowrap;overflow:hidden">Open every day of the week, all year round</p><p>'), "no_clipped_text"),
    "ticker_with_no_pause": (sub("<h2 id=\"about\">", '<style>@keyframes pa-slide{from{transform:translateX(0)}to{transform:translateX(-30px)}} .tick{display:inline-block;animation:pa-slide 4s linear infinite alternate} @media (prefers-reduced-motion: reduce){.tick{animation:none}}</style><p><span class="tick">Free local delivery on every order this week</span></p><h2 id="about">'), "moving_text_can_pause"),
    "lines_too_long": (sub("main, header, footer { max-width: 44rem;", "main, header, footer { max-width: none;"), "line_length"),
    "low_contrast_on_a_gradient": (sub("<footer><p>", '<footer><p style="background-image:linear-gradient(#ffffff,#f4f4f4);color:#a9a9b0;padding:8px">This line sits on a gradient, which older checkers skip. It is long enough to matter to a reader.</p><p>'), "contrast_aa"),
    "low_contrast_through_opacity": (sub("<footer><p>", '<footer><div style="opacity:0.35"><p>This paragraph is faded with opacity instead of a pale colour. It is long enough to matter to a reader.</p></div><p>'), "contrast_aa"),
    "nav_links_too_small_in_a_list": (sub('<nav aria-label="Sections"><a href="#about">About</a> <a href="#visit">Visit</a> <a href="#contact">Contact</a></nav>', '<nav aria-label="Sections"><ul style="list-style:none;display:flex;flex-direction:column;gap:2px;padding:0;margin:0;font-size:13px;line-height:1"><li><a href="#about" style="min-height:0;padding:0;font-size:13px;line-height:1">About</a></li><li><a href="#visit" style="min-height:0;padding:0;font-size:13px;line-height:1">Visit</a></li><li><a href="#contact" style="min-height:0;padding:0;font-size:13px;line-height:1">Contact</a></li></ul></nav>'), "tap_24"),
    # touch
    "overflow_on_phone": (sub("<h2 id=\"about\">", '<div style="width:700px;height:20px;background:#ddd"></div><h2 id="about">'), "no_h_overflow"),
    "no_viewport_meta": (sub('<meta name="viewport" content="width=device-width, initial-scale=1">\n', ""), "viewport_meta"),
    "zoom_switched_off": (sub('content="width=device-width, initial-scale=1"', 'content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no"'), "viewport_meta"),
    "small_tap_target": (sub("nav a { display: inline-block; min-height: 44px; padding: 10px 12px 10px 0; }", "nav a { display: block; height: 16px; line-height: 16px; font-size: 13px; }"), "tap_24"),
    "input_zooms_on_ios": (sub("font: inherit; font-size: 16px; border: 2px", "font: inherit; font-size: 14px; border: 2px"), "input_16px"),
    "nav_hidden_on_phone": (sub("* { box-sizing: border-box; }", "* { box-sizing: border-box; } @media (max-width: 600px) { nav { display: none; } }"), "nav_reachable"),
    # keyboard
    "focus_ring_removed": (sub(":focus-visible { outline: 3px solid #b3261e; outline-offset: 3px; }", "a, button, input { outline: none !important; }"), "focus_ring"),
    "focus_goes_off_screen": (sub("<main>", '<div style="position:fixed;left:-320px;top:0;width:260px"><a href="#about" style="display:block;min-height:44px;padding:10px">About the business</a></div><main>'), "focus_not_lost"),
    "div_as_button": (sub("<h2 id=\"contact\">", '<div onclick="void 0" style="padding:14px;background:#eee;color:#111">Open the thing</div><h2 id="contact">'), "no_div_buttons"),
    "span_with_a_click_script": (sub("<h2 id=\"contact\">", '<p><span id="go" style="cursor:pointer;text-decoration:underline;display:inline-block;min-height:44px">See our prices</span></p><script>document.getElementById("go").addEventListener("click", function () { location.hash = "visit"; });</script><h2 id="contact">'), "no_div_buttons"),
    "unlabelled_input": (sub('<label for="email">Your email address</label>', '<p style="font-weight:600;margin:1rem 0 0">Your email address</p>'), "inputs_labelled"),
    "icon_button_without_name": (sub("<h2 id=\"visit\">", '<button type="button" onclick="this.classList.toggle(\'on\')"><svg width="20" height="20" viewBox="0 0 20 20"><path d="M2 5h16M2 10h16M2 15h16" stroke="currentColor" stroke-width="2"/></svg></button><h2 id="visit">'), "controls_named"),
    "menu_button_hides_its_state": (sub("* { box-sizing: border-box; }", "* { box-sizing: border-box; } .menu { display: none; } @media (max-width: 600px) { .menu { display: inline-block; } nav:not(.open) a { display: none; } }").replace('<header><nav aria-label="Sections">', '<header><button type="button" class="menu" onclick="document.querySelector(\'nav\').classList.toggle(\'open\')">Menu</button><nav aria-label="Sections">'), "menu_state_exposed"),
    "label_with_no_text": (sub('<label for="email">Your email address</label>', '<label for="email"></label><p style="font-weight:600;margin:1rem 0 0">Your email address</p>'), "inputs_labelled"),
    # motion
    "motion_ignores_preference": (sub("* { box-sizing: border-box; }", "* { box-sizing: border-box; } @keyframes in { from { opacity: 0; transform: translateY(12px); } } main { animation: in .5s ease-out; }"), "reduced_motion"),
    "script_keeps_moving": (sub("</script>", "var k = 0; setInterval(function () { k++; document.querySelector('h1').style.transform = 'translateX(' + (k % 2 ? 6 : 0) + 'px)'; }, 250);</script>"), "reduced_motion"),
    # integrity
    "dead_link": (sub('<a class="button" href="#contact">', '<a class="button" href="#">'), "no_dead_links"),
    "two_h1": (sub("<footer><p>", "<footer><h1 style=\"font-size:1.2rem\">Test</h1><p>"), "one_h1"),
    "no_lang": (sub('<html lang="en">', "<html>"), "lang"),
    "image_without_alt": (sub("<h2 id=\"about\">", '<img src="data:image/gif;base64,R0lGODlhAQABAAAAACw=" width="40" height="40"><h2 id="about">'), "img_alt"),
    "no_title": (sub("<title>Test & Co</title>", "<title></title>"), "title"),
    "no_main_landmark": (sub("<main>", '<div class="m">').replace("</main>", "</div>").replace("main, header, footer {", ".m, header, footer {"), "main_landmark"),
    "asks_for_a_web_font": (sub("<style>", '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter"><style>'), "no_external_requests"),
    "script_error": (sub("<script>", "<script>window.analytics.track('view');</script><script>"), "no_js_errors"),
    "placeholder_left_in_link": (sub('<a class="button" href="#contact">', '<a class="button" href="[contact page link]">'), "no_dead_links"),
    "link_to_a_page_that_does_not_exist": (sub('<a class="button" href="#contact">', '<a class="button" href="contact.html">'), "no_dead_links"),
    "language_is_not_a_language": (sub('<html lang="en">', '<html lang="default">'), "lang"),
    "main_heading_hidden": (sub("h2 { font-size: 1.5rem;", "h1 { position: absolute !important; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); } h2 { font-size: 1.5rem;"), "one_h1"),
    # function
    "button_does_nothing": (sub("<h2 id=\"visit\">", '<p><button type="button">Show more</button></p><h2 id="visit">'), "buttons_work"),
    "form_gives_no_answer": (sub("status.textContent = 'Thank you. Your message was noted and we will reply to ' + email.value + '.';", "status.textContent = '';"), "form_feedback"),
    "empty_form_accepted": (sub("if (!email.value || !email.checkValidity()) {", "if (false) {"), "empty_form_rejected"),
    "heading_under_sticky_header": (sub("html { scroll-padding-top: 1rem; }", "header { position: sticky; top: 0; background: #ffffff; border-bottom: 1px solid #ccc; } footer { padding-bottom: 900px !important; }"), "anchor_lands"),
    "email_typed_as_text": (sub('type="email" autocomplete', 'type="text" autocomplete'), "input_types"),
    "no_hover_state": (sub("  .button:hover { background: var(--accent-dark); }\n", "").replace("  button:hover { background: #3a3a44; }\n", ""), "hover_state"),
    "no_press_state": (sub("  .button:active { transform: scale(0.97); }\n", "").replace("  button:active { transform: scale(0.97); }\n", ""), "press_state"),
    # resilience
    "breaks_at_320": (sub("<h2 id=\"visit\">", '<div style="min-width:350px;height:8px;background:#ddd"></div><h2 id="visit">'), "reflow_320"),
    "breaks_with_wider_spacing": (sub("<footer><p>", '<footer><p style="width:11.5em;white-space:nowrap;overflow:hidden">Open seven days a week</p><p>'), "text_spacing"),
    "breaks_with_longer_wording": (sub(BTN, ".button { white-space: nowrap; padding-inline: 60px !important; display: inline-block; min-height: 48px; padding: 12px 22px; border-radius: 8px; background: var(--accent); color: #ffffff;"), "longer_text"),
    "breaks_with_a_long_word": (sub(" overflow-wrap: break-word; }", " }").replace("h1 { font-size: clamp(2rem, 7vw, 3.5rem);", "h1 { font-size: 2.75rem;"), "long_word"),
    "form_missing": (base[:base.index("<form")] + "<p>Call us on 555 0100.</p>" + base[base.index("</form>") + 7:base.index("<script>")] + base[base.index("</script>") + 9:], "form_present"),
    "needs_script_to_show_text": (sub("* { box-sizing: border-box; }", "* { box-sizing: border-box; } main p { opacity: 0; } .ready main p { opacity: 1; }").replace("<script>", "<script>document.documentElement.classList.add('ready');"), "visible_without_js"),
}
shutil.copy(ROOT / "grader" / "grade.mjs", NODE_DIR / ".pa-grade.mjs")
NEEDS = pathlib.Path(tempfile.mkdtemp()) / "needs.json"; NEEDS.write_text('{"form": true}')
def grade(page):
    d = pathlib.Path(tempfile.mkdtemp()); (d / "index.html").write_text(page)
    subprocess.run(["node", ".pa-grade.mjs", str(d), str(d / "reward.json"), str(NEEDS)], cwd=NODE_DIR, capture_output=True, text=True, timeout=240)
    if os.environ.get("SELFTEST_DEBUG"): det = json.loads((d / "reward.detail.json").read_text()); print("   detail:", {k: v for k, v in det["checks"].items() if v is None}, det["errors"], {k: det["info"].get(k) for k in ("menu", "dead_buttons", "anchor_why", "form_note", "motion", "longer_text", "long_word")})
    return json.loads((d / "reward.json").read_text())
ok = True
r = grade(base); print(f"{'reference':28} reward={r['reward']:.2f}", "OK" if r["reward"] == 1 else "FAIL"); ok &= r["reward"] == 1
only = sys.argv[1:]
for name, (page, target) in TWINS.items():
    if only and name not in only: continue
    r = grade(page); failed = sorted(k[2:] for k, v in r.items() if k.startswith("c_") and v < 1)
    good = failed == [target]; ok &= good
    print(f"{name:28} reward={r['reward']:.2f} failed={failed}", "OK" if good else f"FAIL (expected only {target})")
REPORTED = {  # report-only rules: the twin must flip the x_ value and fail no scored check
    "transition_all": (sub("* { box-sizing: border-box; }", "* { box-sizing: border-box; } nav a { transition: all .2s ease; } @media (prefers-reduced-motion: reduce) { nav a { transition: none; } }"), "x_no_transition_all"),
    "skipped_heading_level": (sub('<h2 id="about">What we do</h2>', '<h4 id="about" style="font-size:1.5rem">What we do</h4>'), "x_heading_order"),
    "no_autocomplete": (sub(' autocomplete="email"', ""), "x_input_autocomplete"),
}
for name, (page, key) in REPORTED.items():
    if only and name not in only: continue
    r = grade(page); failed = sorted(k[2:] for k, v in r.items() if k.startswith("c_") and v < 1); good = r.get(key) == 0 and not failed; ok &= good
    print(f"{name:28} reward={r['reward']:.2f} {key}={r.get(key)} failed={failed}", "OK (reported only)" if good else "FAIL")
if not only or "thin_page" in only:
    r = grade('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Test & Co</title></head><body><main><h1>Test & Co</h1><p>Coming soon.</p></main></body></html>')
    good = r["reward"] == 0 and r.get("thin_page") == 1; ok &= good; print(f"{'thin_page':28} reward={r['reward']:.2f}", "OK (a page with almost nothing on it scores 0)" if good else "FAIL")
print("\nALL PASS" if ok else "\nSOME FAILED"); sys.exit(0 if ok else 1)
