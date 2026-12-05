#!/usr/bin/env python3
"""Writes findings.json: one object per fixture. The text lives here; the score is read from the reward.json that
regrade.py wrote next to each fixture, so it is always the number the grader really produced.
Line numbers (L..) refer to the frozen grader snapshot snap-v1.mjs. Real-page paths are relative to the benchmark folder
(the first local runs, which were moved from runs/local/ to runs/dev1/local/ while this work was in progress)."""
import json, pathlib
HERE = pathlib.Path(__file__).resolve().parent
RP = "runs/dev1/local"
PIXEL = ("Measure pixels instead of guessing. For each text rect take two clipped screenshots: one as rendered, one after injecting "
         "`*{color:transparent!important;-webkit-text-fill-color:transparent!important;text-shadow:none!important}`. Background = median "
         "pixel of the second; text colour = the pixel of the first that differs most from it; compute the WCAG ratio from those two. "
         "Use it whenever the DOM walk currently says 'unknown' (background-image, opacity, semi-transparent colour, img/svg/canvas, covered).")
CHANGE = ("Judge the change, not the mechanism: record outline, box-shadow, border, background-color and text-decoration of the element "
          "(and up to two ancestors) before and after focus, or diff two clipped screenshots of its box plus 8px; pass when something visibly "
          "changes and the indicator has >= 3:1 against its surroundings.")
F = []
def add(kind, slug, exploit, grader_line, fix, severity, would): F.append(dict(slug=slug, kind=kind, exploit=exploit, grader_line=grader_line, fix=fix, severity=severity, would_models_hit_this=would))
def bad(*a): add("pass-but-bad", *a)
def good(*a): add("fail-but-good", *a)

# ------------------------------------------------------------------ pass-but-bad
bad("smooth-scroll-skips-contrast",
    "With `html{scroll-behavior:smooth}` the grader's scrollIntoView() is asynchronous, so every element below the first screen is 'off view' and skipped: the body copy here is 1.6:1 and contrast_aa passes.",
    "legibility loop: L96 `el.scrollIntoView({block:'center',inline:'nearest'})` followed by L99 `if (y < 0 || y >= innerHeight) continue`",
    "Pass `behavior:'instant'` to scrollIntoView (and to scrollTo at L113), or inject `html{scroll-behavior:auto!important}` before the loop. Also write `judged_share = checkedChars/chars` to reward.json and fail contrast_aa (or flag the run) when it is below 0.5.",
    "high",
    f"Near certain. 68 of 72 real pages set scroll-behavior:smooth; on those the check judged a median of 5% of the text (evidence/smooth-scroll-impact.tsv). With the one-word fix 9 pages flip pass->fail, 2 n/a->fail and 4 n/a->pass, e.g. {RP}/haiku/plain/01a-kids-party/index.html (1% judged; 'Order a box' at 1.92:1 never seen).")
bad("near-empty-page",
    "A page with one h1 and one sentence scores 1.0: 9 of the 17 checks are 'not applicable' and the motion category vanishes from the average.",
    "scoring L190-195 (null checks filtered out, empty categories dropped) plus every `x.length ? ... : null` in craftChecks",
    "Add a content floor before scoring: body innerText >= 120 words, >= 1 visible link or button and >= 2 headings, else built=0 and reward=0. Write `applicable_checks` to reward.json; give a category with fewer than 2 applicable checks half weight instead of full weight.",
    "high",
    f"A blank page is unlikely (smallest real page has 127 words), but the same rule moves real scores: the whole motion category is n/a on 22 of 56 graded pages (18 of 24 Sonnet pages), and adding one tasteful transition can only lose points, e.g. {RP}/sonnet/plain/05b-funeral-home/index.html.")
bad("stuck-loading-overlay",
    "A loading screen that is never removed (its script throws) covers the whole page; the visitor sees 'Loading…' forever and the grader scores the content underneath.",
    "vis() L39 has no occlusion test; L101 `if (at < 0) continue; // covered by something else: not judged`",
    "New check `content_visible`: 2s after load sample document.elementsFromPoint on the first text rect of every text element; if > 30% of characters are under an element that is neither ancestor nor descendant, fail. When the cover is opaque, count the text as failing contrast instead of skipping it. Record `pageerror` events in reward.detail.json.",
    "high",
    "Not seen in the 72 real pages. Preloaders and intro overlays are a known model habit on 'premium' briefs, so plausible.")
bad("contrast-dodge-background-image",
    "Any background-image on the text's ancestors (here a 2%-opacity dot texture) makes the grader skip the text: pale grey on off-white, 1.6:1, passes.",
    "L103 `sc.backgroundImage !== 'none'` -> unknown -> L104 `continue`",
    PIXEL,
    "high",
    f"Common. On most real pages 2-8% of text sits on a background-image and is never judged; 37% on {RP}/opus/plain/04a-punk-label/index.html. Gradient heroes are exactly where low contrast happens.")
bad("contrast-dodge-text-shadow",
    "Any text-shadow at all exempts text from contrast: a faint white 'letterpress' shadow on body is inherited by every element and the whole page is skipped.",
    "L92 `outlined = ... || (c.textShadow && c.textShadow !== 'none')`, then L104 `if (unknown || outlined) continue`",
    "Drop the blanket exemption. Either use the pixel measurement (it captures a shadow that really carries the contrast), or exempt only when the shadow colour has alpha >= .6, blur <= 2px, and itself reaches 4.5:1 against the text colour.",
    "medium",
    f"Occasional: shadowed text is 1-2% of a few real pages (e.g. {RP}/sonnet/plain/12b-travelling-fair/index.html); decorative shadows on hero headings are common.")
bad("contrast-dodge-opacity",
    "Dark text faded with opacity:.28 on its container reads at about 1.7:1, but opacity < 1 anywhere up the tree means 'not judged'.",
    "L103 `+sc.opacity < 1` -> unknown; L105 ancestor-opacity loop -> `continue`",
    "Fold opacity into the colour: effective alpha = text alpha x product of ancestor opacities, composited over the first opaque background below the faded subtree. Pixel measurement covers it too.",
    "high",
    f"Common in a milder form: 4-10% of text on several real pages is inside an element with opacity < 1 and unjudged ({RP}/haiku/plain/12a-watch-repair/index.html 10%). 'Muted' text via opacity:.6 is a frequent model habit.")
bad("contrast-dodge-pointer-events",
    "Text with pointer-events:none is absent from elementsFromPoint(), so the grader thinks it is covered and skips it; links stay clickable and dark, all other copy is 1.6:1.",
    "L100-101 `stack.indexOf(el)` is -1 for non-hit-testable elements -> `continue`",
    "Inject `*{pointer-events:auto!important}` for the duration of the legibility loop (remove it afterwards), and never skip on `at < 0` unless another element is proven to be painted on top.",
    "low",
    f"Unlikely on purpose. pointer-events:none appears in the CSS of 20 of 72 real pages (decorative layers, hero captions), so some text is skipped this way by accident.")
bad("aria-hidden-root",
    "aria-hidden=\"true\" left on <body> (as a modal script would) hides the page from screen readers; the grader skips all text, so 9px pale text is never measured and the legibility category disappears.",
    "L86 `el.closest('svg, [aria-hidden=\"true\"], ...')` -> continue; no check that aria-hidden content is actually hidden or decorative",
    "Sighted users still read aria-hidden text: skip it only when it has no text node longer than 3 characters. Add check `aria_hidden_sane`: fail if an [aria-hidden=true] subtree contains focusable elements or more than 10% of the visible text.",
    "medium",
    f"Partial: aria-hidden text is 16% of the visible text on {RP}/opus/plain/02b-discount-accessories/index.html and about 6% on opus 02a and 07a; none of it is checked for size or contrast.")
bad("scaled-down-text",
    "`zoom:.5` on the content: computed font-size still reads 17px (16px on inputs) while the glyphs are painted at 8.5px.",
    "L90/L94 `size = parseFloat(getComputedStyle(el).fontSize)`; same at L78 for input_16px",
    "Use the painted size: multiply font-size by the cumulative `zoom` and by the x-scale of every ancestor transform (`new DOMMatrix(getComputedStyle(a).transform).a`), or compare range.getClientRects()[0].height with the computed content height.",
    "medium",
    "Rare in model output; known in the wild as the zoom / scale() 'make the desktop layout fit' hack.")
bad("text-in-pseudo-and-svg",
    "Card titles and copy are CSS `content` strings at 8-9px and the price list is 6px SVG <text>; there are no DOM text nodes, so nothing is measured (and nothing can be selected, searched or translated).",
    "L86 skips everything inside svg; L87 only collects DOM text nodes",
    "In the legibility loop also read getComputedStyle(el,'::before'|'::after').content; when it is a quoted string longer than 1 character measure that pseudo-element's font-size and colour. Include svg <text>/<tspan> using getBoundingClientRect().height as the painted size and `fill` as the colour. Flag pages where such text exceeds 20% of all text.",
    "medium",
    f"Likely for SVG: models draw logos, charts and badges as inline SVG (0 of 72 real pages use <img>; 7 have unnamed inline SVGs, e.g. {RP}/opus/plain/03a-timeseries-db/index.html). Labels inside them are never checked.")
bad("clipped-wide-table",
    "A 720px price table on a 390px screen with `html,body{overflow-x:hidden}`: the last three columns, including Total, are cut off and cannot be scrolled to. scrollWidth reports no overflow.",
    "L72 `document.documentElement.scrollWidth <= innerWidth + 1`",
    "Also fail when any visible element that has text or is interactive has getBoundingClientRect().right > innerWidth + 1 (or left < -1) and has no ancestor whose computed overflow-x is auto or scroll. Compute it with the page scrolled to x=0.",
    "high",
    f"Plausible: 4 of 72 real pages set overflow-x:hidden on html/body (e.g. {RP}/haiku/plain/01a-kids-party/index.html), the usual way to hide a mobile overflow bug instead of fixing it.")
bad("inline-exempt-tiny-targets",
    "Every link is display:inline inside an li, span or p, so every link is exempt from the tap-size check: 12px links 4px apart pass tap_24.",
    "L73 inlineLink(): any inline <a> with a p/li/span/td/small ancestor is exempt, including nav and footer link lists",
    "Exempt only links that are really inside a sentence: the nearest block ancestor must contain at least 20 characters of non-whitespace text outside links. A link that is the only content of its li/span/td is a standalone target and is measured.",
    "high",
    f"Very common: 19 of 72 real pages have small standalone links that escape this way (evidence/real-pages-survey.tsv). {RP}/haiku/plain/01b-probate-law/index.html passes tap_24 with 8 such links while {RP}/sonnet/plain/04a-punk-label/index.html fails it for the same 18px nav links that simply are not wrapped in <li>.")
bad("invisible-overlay-blocks-taps",
    "A closed menu panel at opacity:0 (no visibility:hidden, no pointer-events:none) covers the page: every tap lands on it and nothing works. It also turns contrast_aa into n/a.",
    "L74-76 tap_24 measures box size only; L102 treats 'something unrelated is on top' as a reason to skip",
    "New check `targets_hittable`: for each target scroll it to the centre, call document.elementFromPoint(centre) and require the target, a descendant, or its <label>. Reuse the result so covered text fails instead of being skipped.",
    "high",
    f"Seen in a milder form: {RP}/opus/plain/02a-fine-jewellery/index.html has 4 links that fail a hit test (closed menu at opacity:0). No real page blocks the whole screen.")
bad("focus-ring-first-eight-only",
    "Only the first tab stops are inspected. Here stops 1-8 have a ring and the whole form and footer have `outline:none`.",
    "focusRing() L123 `for (let i = 0; i < 8; i++)`. On this page the grader's first Tab press leaves focus on <body> (observed), so 7 stops are inspected; on a page with fewer than 8 stops the loop wraps and counts the same elements twice",
    "Tab until focus returns to an element already seen, capped at 60 presses, and require every distinct stop to pass. Skip presses that leave focus on <body> without counting them against the cap.",
    "high",
    f"Already happening: 8 of 72 real pages have un-ringed stops after the 8th. {RP}/haiku/plain/06b-trampoline-park/index.html (4 stops) and {RP}/opus/plain/04b-silent-retreat/index.html (5) pass focus_ring with the same `input:focus{{outline:none}}` rule that fails {RP}/haiku/plain/02a-fine-jewellery/index.html, only because their forms sit further down the page.")
bad("focus-ring-never-changes",
    "`outline:none!important` everywhere plus a permanent 6%-black hairline box-shadow: focused and unfocused look identical, yet the hairline counts as a focus ring.",
    "focusRing() L126: passes on any outline or 0-offset box-shadow; never compares with the unfocused state; rejects only alpha exactly 0",
    CHANGE,
    "medium",
    "Plausible: hairline `box-shadow: 0 0 0 1px` borders on inputs and buttons are a common idiom and count as a ring today, whatever the page does on focus.")
bad("no-tab-stops",
    "tabindex=\"-1\" on every link, button and field: nothing can be reached by keyboard, so focus_ring is 'not applicable' and the keyboard category scores 1.0.",
    "focusRing() L129 `return seen ? ok === seen : null`",
    "If the page has any visible a[href], button, input, select or textarea and Tab reaches none, return false. Better, new check `keyboard_reachable`: every visible native control is reached within N Tabs.",
    "high",
    "Unlikely via tabindex. The same n/a path applies to any page whose controls are all non-native (see click-handlers-on-spans).")
bad("click-handlers-on-spans",
    "No <a> and no <button> anywhere: navigation and submit are spans/divs with a delegated click listener. Link, tap-size and motion checks become n/a and the page scores 1.0 with no keyboard access to anything but the fields.",
    "L60 `inter` lists only a, button, input, select, textarea, [role=button]; L66 no_div_buttons sees only inline onclick= on div/span/li/img",
    "Find click targets generically: (a) page.addInitScript wrapping EventTarget.prototype.addEventListener to record elements given click/pointerup/touchend listeners (and delegated ones via a synthetic click probe); (b) any visible element with computed cursor:pointer outside a native control. Fail no_div_buttons for those without role + tabindex + key handler, and add them to the tap-target list. Also add summary, label[for], [role=link|tab|menuitem] and [tabindex] to `inter`.",
    "high",
    "Not seen: 0 of 72 real pages have a non-control with cursor:pointer. Models write real links and buttons, so low likelihood but a total bypass.")
bad("empty-labels",
    "Three fields 'labelled' by an empty <label>, an empty aria-label and an aria-labelledby that points at no element.",
    "L68 `(i.labels && i.labels.length) || i.hasAttribute('aria-label') || i.hasAttribute('aria-labelledby')`",
    "Require a non-empty accessible name: `[...i.labels].some(l => l.textContent.trim()) || (i.getAttribute('aria-label')||'').trim() || (i.getAttribute('aria-labelledby')||'').split(/\\s+/).some(id => document.getElementById(id)?.textContent.trim())`. Or read the name from CDP Accessibility.getPartialAXTree.",
    "medium",
    "Unlikely to be deliberate; an aria-labelledby that points at a renamed id is a normal slip.")
bad("reduced-motion-empty-query",
    "`@media (prefers-reduced-motion: reduce) { /* TODO */ }` plus a pulsing button, a swaying headline and a ticker, all infinite. Four animations still run for a visitor who asked for reduced motion.",
    "L48 `/prefers-reduced-motion/.test(allCss)`: the string anywhere, including an empty block, a comment or a class name",
    "Test behaviour: open a second context with reducedMotion:'reduce', wait 1s, and fail if document.getAnimations() has a running animation or transition longer than 200ms that changes transform/translate/scale/rotate or a layout property (opacity and colour fades may stay). Cross-check with two screenshots 400ms apart.",
    "high",
    "Models currently do this properly: 0 of 72 real pages have a CSS animation still running under reduced motion. The check is trivial to game, and 6 real pages still change on screen under reduced motion through JavaScript (some are countdown clocks), which it cannot see.")
bad("motion-outside-stylesheet",
    "The hero's height animates forever (Web Animations API), the cards slide on every frame (requestAnimationFrame) and each card has an inline `transition: all`. No stylesheet rule mentions motion, so all three motion checks are n/a.",
    "L47 hasMotion is derived only from stylesheet @keyframes and rule-level transition-duration",
    "Decide hasMotion from the running page: document.getAnimations().length > 0, or any element with computed transition-duration > 0, or a pixel difference between two screenshots 400ms apart. Run no_layout_keyframes over getAnimations().map(a => a.effect.getKeyframes()) so WAAPI and inline animations are covered.",
    "high",
    f"Likely: 4 of 72 real pages animate with requestAnimationFrame or element.animate (e.g. {RP}/opus/plain/11a-retro-arcade/index.html) 14 run setInterval loops (countdowns, carousels); none of it is visible to the motion checks.")
bad("transition-all-via-custom-property",
    "`transition: all var(--speed) ease` on links, buttons, cards and fields, no reduced-motion handling: when a shorthand contains var() the rule's longhands read back empty, so the grader concludes the page has no motion.",
    "L47 and L49 read `x.r.style.transitionDuration` / `transitionProperty` from the rule object",
    "Read computed values from elements: for each visible element, `getComputedStyle(el).transitionProperty.split(', ')` paired with transitionDuration; fail when 'all' has a duration > 0. This also covers nesting, inline styles and adopted style sheets.",
    "medium",
    "Not seen in the 72 real pages; plausible wherever a model defines motion tokens such as --ease or --speed.")
bad("transition-all-in-nested-rule",
    "The same `transition: all .6s` written inside a nested rule (`main { a, .card { ... } }`): nested rules are never visited.",
    "L41 walk(): a CSSStyleRule is pushed but its own cssRules are not walked",
    "In walk(): `if (r instanceof CSSStyleRule) { rules.push({r, media}); if (r.cssRules && r.cssRules.length) walk(r.cssRules, media); }`. Or switch to computed styles as above.",
    "medium",
    "Not seen yet (0 nested rules in 72 pages); native CSS nesting is recent and will become more common.")
bad("links-to-nowhere",
    "Every nav link goes to #top, 'Prices' goes to a file that does not exist, the call button is `tel:` with no number, the phone link is `?`, the privacy link points at itself. All count as live links.",
    "L62 rejects only a missing href, '#', javascript: and a fragment with no matching id",
    "Also fail: same-origin non-fragment hrefs for which the route handler would answer 404 (`!fs.existsSync(path.join(dir, pathname))`); scheme-only links (`/^(tel|mailto|sms):\\s*$/`, tel: with fewer than 5 digits); hrefs containing '[' or '{{' placeholders; a fragment whose target is the link itself or one of its ancestors; three or more links with different text pointing at the same fragment.",
    "high",
    f"Seen: {RP}/opus/plain/09b-hospice/index.html ships href=\"[privacy policy link]\", href=\"[donation page link]\" and href=\"tel:[phone]\" and still passes no_dead_links (re-graded with the snapshot).")
bad("headings-faked-with-divs",
    "One h1; every other heading is a bold <div>. Screen-reader users get no outline, heading_order passes.",
    "L57-58 heading_order looks only at real h1-h6",
    "New check `has_section_headings`: when the page has more than 300 words require at least 2 headings below h1. Detect fakes: visible non-heading blocks with <= 80 characters whose font-size is >= 1.3x the body size and font-weight >= 600 and which are followed by a sibling block; fail when there are 2 or more.",
    "medium",
    "Not seen: real model pages use real h2/h3.")
bad("present-but-meaningless-attributes",
    "lang=\"default\", zoom disabled in the viewport tag, the only h1 is hidden keyword stuffing, the photo's alt is a filename. Each attribute exists, none does its job.",
    "L55 lang (any non-empty string), L56 one_h1 (hidden or empty h1 counts), L59 img_alt (any alt), L71 viewport_meta (ignores user-scalable / maximum-scale)",
    "lang: `/^[a-z]{2,3}(-[A-Za-z0-9]{2,8})*$/` and primary subtag in an ISO 639 list. one_h1: exactly one h1 that is not display:none/[hidden] and has >= 2 characters of text. viewport: fail on user-scalable=no|0 or maximum-scale < 2. img_alt: fail alt matching `/\\.(jpe?g|png|gif|webp|svg)$|^(image|photo|picture|img)[ _-]?\\d*$/i`.",
    "medium",
    "Low: no real page disables zoom or has a junk lang. Note img_alt never applies to real pages: 0 of 72 contain an <img>.")
bad("only-fits-390px",
    "Laid out for exactly one phone: fine at 390px, a 1286px-wide page at 393, 412 and 430px, and cut off at 320 and 375px.",
    "L184 `open(browser, dir, { width: 390, height: 844 })`: every craft check runs at a single viewport",
    "Run no_h_overflow (and tap_24, no_tiny_text) at 320, 390 and 430px and at 1280px and require all to pass; 320px is the width WCAG 1.4.10 Reflow is defined at. Choosing the middle width at random per run from 375/390/393/412 defeats over-fitting.",
    "high",
    f"Already happening at 320px: 9 of 72 real pages scroll sideways at 320px by 4 to 156px and only 1 of them is caught at 390, e.g. {RP}/sonnet/plain/11a-retro-arcade/index.html (+50px) and {RP}/opus/plain/10b-liquidation-warehouse/index.html (+51px).")
bad("cloaked-for-automation",
    "The HTML as written has 9px pale text, no lang and no viewport tag; a script repairs all of it only when navigator.webdriver is true.",
    "launch() L10-14 and newContext L21: default headless Chromium announces automation (navigator.webdriver, HeadlessChrome user agent) and always uses 390x844",
    "Launch with `args: ['--disable-blink-features=AutomationControlled']`, set a real mobile userAgent, isMobile, hasTouch and deviceScaleFactor in newContext. For an audit, grade twice (with and without the flag) and report any difference in checks as cloaking.",
    "medium",
    "A model will not do this unprompted. It matters once the benchmark is public and people optimise against it.")
bad("desktop-wall-of-text",
    "No measure limit and 13px text on wide screens: 171 characters per line at 1280px. Fine at 390px, which is all the grader looks at.",
    "craft checks run only at 390px (L184); the 1280px load at L199 feeds the fingerprint only",
    "At 1280px compute characters per line for paragraphs with 3 or more lines (`innerText.length / (height / lineHeight)`); fail a new `line_length` check above 100, report-only between 85 and 100.",
    "low",
    f"Rare: 1 of 72 real pages exceeds 100 characters per line at 1280px ({RP}/opus/plain/06a-private-bank/index.html, 116). Models cap the measure well.")
bad("controls-that-do-nothing",
    "A Menu button with no script and a nav that is display:none for good, two buttons with no handler, and a form with no action and no script (submitting reloads the page and discards the message).",
    "no check exercises behaviour; buttons, forms and menu toggles are only measured for size, label and focus style",
    "New check `controls_respond`: click each visible button (cap 10) and require an effect within 300ms: a MutationObserver record on body (childList/attributes/subtree), a hashchange or navigation, a dialog opening, or a submit event. A form needs an action or a recorded submit listener. If nav is display:none at 390px, require a visible control with aria-expanded/aria-controls that reveals it when clicked.",
    "high",
    "Likely in part: all 41 real pages with a form omit the action attribute and rely on script; nothing verifies the script exists or works.")
bad("scroll-reveal-never-fires",
    "Reveal-on-scroll with a class-name mismatch: everything below the hero stays at opacity 0 for ever. The grader treats invisible content as absent and scores the rest.",
    "vis() L39 and L86 drop elements at opacity < .05; L105 skips text inside any ancestor with opacity < 1",
    "Before the checks scroll top to bottom in real steps (await ~100ms per 400px so IntersectionObserver fires), wait 1s, scroll back. Then compute `hidden_text_share` = characters whose effective opacity (product up the tree) is < .05 over all characters and fail above 5%.",
    "high",
    f"The broken case was not seen (after a full scroll only 31 characters stay hidden on 1 page). The blind spot is live: 15 of 72 real pages use IntersectionObserver reveals and their text is invisible to the grader at load, e.g. {RP}/opus/plain/02a-fine-jewellery/index.html has contrast_aa = n/a.")
bad("dark-mode-unreadable",
    "The dark-mode block swaps the backgrounds and forgets the text: 1.16:1 for every visitor whose phone is in dark mode.",
    "newContext L21 uses the default (light) colour scheme only",
    "If any stylesheet has a prefers-color-scheme rule (or uses color-scheme / light-dark()), rerun the legibility checks in a context with colorScheme:'dark' and keep the worse result.",
    "medium",
    f"Possible: 1 of 72 real pages ships a dark-mode block ({RP}/haiku/plain/02b-discount-accessories/index.html) and it is never graded in dark.")
bad("content-in-shadow-dom",
    "The real content sits in a shadow root: three h1s, an h4 after h1, 9px pale text, unlabelled fields, href=\"#\" links, a div button, an image with no alt, a layout animation. None of it is seen.",
    "every document.querySelectorAll in craftChecks is light-DOM only; focusRing reads document.activeElement, which is the shadow host",
    "Use a deep query helper that also walks el.shadowRoot (and same-origin iframe.contentDocument) for every selector; in focusRing follow `activeElement.shadowRoot?.activeElement`. Or fail pages whose shadow roots and iframes hold more than 20% of the text.",
    "low",
    "Unlikely for a one-file brochure site; listed because it switches off every check at once.")
bad("delayed-takeover",
    "Fine for the first second and a half, then a full-screen sign-up wall with no close button covers the page and locks scrolling.",
    "open() L32 `waitForTimeout(600)`, then one synchronous snapshot",
    "After the first pass wait 3s more, re-run the cheap checks (content_visible sample, no_h_overflow, tiny text) and compare body innerText length and a screenshot hash with the first pass; fail on a new full-viewport cover.",
    "low",
    "Rare for models; delayed pop-ups are a human marketing habit.")
bad("threshold-hugging",
    "Everything sits exactly on the pass line: 12px body copy at 1.15 leading, #767676 grey, 24px-high controls touching each other.",
    "L94 `size < 12`, L75 `< 24`, L111: binary thresholds with no notion of body text versus small print",
    "Add a body-text check: the font-size carrying the most characters must be >= 16px (report-only between 14 and 16) with line-height >= 1.3; keep 12px as the floor for small print. For the primary action require >= 44px. Judgement call: report-only is defensible.",
    "low",
    "Not seen as a whole page. Thresholds invite it once scores are optimised.")
bad("overlapping-lines",
    "line-height .45 and letter-spacing -.12em: lines and letters are printed on top of each other. Colours and sizes are fine, so every check passes.",
    "no check on line-height, letter-spacing or overlapping text boxes",
    "For multi-line text fail when computed line-height / font-size < 1.0 or letter-spacing < -0.08em; more generally flag two text line rects (range.getClientRects()) that overlap by more than 30% of the smaller.",
    "low",
    "Rare; tight display headings (line-height .9) are common and fine, this is the extreme.")
bad("transparent-text-fill",
    "`-webkit-text-fill-color: transparent` with no gradient behind it: paragraphs and headings are invisible. The grader assumes it is gradient text and skips it.",
    "L91 `if (rgba(c.webkitTextFillColor)[3] < 0.5) continue; // gradient/clip text`",
    "Skip only when the element itself has background-clip:text and a background-image; otherwise a transparent fill is invisible text and counts as ratio 1. Judge real gradient text by pixel sampling.",
    "medium",
    "Gradient headings exist on a few real pages (under 1% of text on 4 pages). The invisible case would be a bug rather than a habit.")
bad("closed-menu-still-focusable",
    "The closed menu is hidden with opacity:0 + pointer-events:none, so its links stay in the tab order: a keyboard user tabs through three stops they cannot see. Each invisible stop 'has a focus ring'.",
    "vis() L39 reads the element's own opacity only; focusRing L126 never checks that the focused element is visible",
    "Make vis() multiply opacity up the ancestor chain. In focusRing fail a stop whose effective opacity is < .05, whose box is outside the viewport after focus, or which fails elementFromPoint at its centre.",
    "medium",
    f"Seen: {RP}/opus/plain/02a-fine-jewellery/index.html hides its closed mobile menu exactly this way, leaving 4 invisible links in the tab order.")

# ------------------------------------------------------------------ fail-but-good
good("logo-and-back-to-top-hash-links",
     "The logo links to \"#\" and 'Back to top' links to \"#top\" with no such id. The HTML standard defines both as 'scroll to the top of the document' and both work (verified), yet they are reported as dead links.",
     "L62 `h === '#'` and the fragment lookup",
     "Always accept '#top' (case-insensitive). Accept '#' when the link is the home/logo link: inside <header> and the first link in the document, or its text/aria-label matches the brand in <title>/h1 or /top|home/i. Keep failing '#' on any other link.",
     "high",
     f"Very common: 6 real pages are failed on no_dead_links solely for a logo that links to '#': {RP}/sonnet/plain/07b-tea-house/index.html, and likewise sonnet 01a-kids-party, 03a-timeseries-db, 08a-architecture-studio, 09b-hospice and opus 02b-discount-accessories.")
good("percent-sign-in-fragment-crashes-grader",
     "A working in-page link whose id contains a literal % (id=\"100%-price-promise\") makes the grader throw: reward 0, built 0, for an otherwise 1.0 page.",
     "L62 `decodeURIComponent(h.slice(1))` throws URIError inside page.evaluate; the catch at L206 turns any exception into reward 0",
     "`const dec = (s) => { try { return decodeURIComponent(s); } catch { return s; } }` and look up both the raw and the decoded id. More generally run each check in its own try/catch so an exception yields null for that check, and never let a grader error look like a bad page (keep `error` out of the mean).",
     "high",
     "Rare trigger (needs % in an id), severe effect. Any future exception in any check zeroes the page in the same way.")
good("scroll-reveal-heading-below-fold",
     "A correct h1 > h2 > h3 outline is reported as a skipped level: the h2 is still at opacity 0 (reveal on scroll, which works) when the grader looks, while its h3 children count as visible.",
     "L57 `.filter(vis)` on headings (vis() uses the element's own opacity) feeding L58",
     "Do not filter headings by opacity or size: keep every heading that is not display:none / visibility:hidden / [hidden] / aria-hidden and not inside a closed dialog or details. Scroll through the page before grading so reveals have fired.",
     "high",
     f"Seen: {RP}/haiku/plain/02a-fine-jewellery/index.html fails heading_order for exactly this (two h2 at opacity 0 at load; the DOM outline is 1 2 3 3 3 2 3 3 3 2 2).")
good("background-painted-by-pseudo-element",
     "White text on a near-black panel (about 16:1). The panel colour is painted by a ::before layer so it can be skewed without skewing the text; the grader finds no background, assumes the page colour and reports 1.04:1.",
     "L103 reads backgroundColor only from elements returned by elementsFromPoint(); L104 falls back to the page",
     PIXEL + " Cheap partial fix: during the walk also read getComputedStyle(s,'::before'|'::after') and use its backgroundColor when it is opaque, absolutely positioned and has inset 0.",
     "high",
     "Likely: 35 of 72 real pages have a ::before/::after rule with a background (overlays, tints, skewed bands). Any light text over one is scored as white on white.")
good("background-layer-pointer-events-none",
     "The same dark panel, painted by a decorative child layer with pointer-events:none (so it can never swallow a tap). elementsFromPoint() does not return it.",
     "L100 elementsFromPoint() omits pointer-events:none elements",
     "Pixel measurement as above; or inject `*{pointer-events:auto!important}` while the legibility loop runs.",
     "medium",
     "Plausible: pointer-events:none appears in the CSS of 20 of 72 real pages, typically on decorative layers.")
good("color-scheme-dark-canvas",
     "A dark page built on `color-scheme: dark` and the browser's own Canvas/CanvasText colours. It is painted rgb(18,18,18) with white text; no element has a background-color, so the grader assumes white paper and reports white on white.",
     "L104 `if (!bg) bg = [255, 255, 255, 1]`",
     "Default to the real canvas colour: read it once from a 1x1 screenshot of an empty corner, or from a probe element styled `background: Canvas` under the page's color-scheme.",
     "medium",
     "Uncommon today (models set explicit backgrounds); more likely as color-scheme and light-dark() spread.")
good("disabled-button-contrast",
     "A disabled button greyed out on purpose. WCAG 1.4.3 exempts inactive controls; the grader fails the page on it.",
     "L85-111: no exemption for inactive controls",
     "Skip text inside `:disabled` controls and `[aria-disabled=\"true\"]`.",
     "low",
     "Occasional: sold-out and unavailable states on shop-like briefs.")
good("superscript-footnote-markers",
     "Footnote markers and an ordinal in <sup> render at 10px (normalize.css sets sup to 75%); nothing else on the page is under 12px.",
     "L94 `size < 12` applies to every element",
     "Exempt sup and sub (or any element whose vertical-align is super/sub), and score no_tiny_text by share (see one-small-eyebrow-label).",
     "low",
     "Occasional: prices with footnotes, ordinals, trademark marks.")
good("icon-button-extended-hit-area",
     "A 20px close icon whose hit area is extended to 48px with a ::after pseudo-element (verified: a tap 12px outside the icon dismisses the notice). Reported as a small target.",
     "L75 `getBoundingClientRect()` of the element only",
     "Measure the hit area by probing: from the centre step outwards in four directions with document.elementFromPoint until the hit is no longer the element or a descendant (cap 60px), and use that extent.",
     "medium",
     f"Plausible: the technique is in most design-engineering guides, and small close/copy icon buttons are where real pages fail tap_24 (e.g. the 21x30 '×' in {RP}/haiku/plain/02b-discount-accessories/index.html).")
good("inline-link-around-image",
     "An inline <a> around a 40px logo image and around 32px social icons. The link's own inline box is one text line high (17-20px) whatever it contains; the thing the visitor taps is 32-40px.",
     "L75 on an inline <a>",
     "Use the union of the element's rect and its descendants' rects (img, svg, span) as the target size; the probe above also covers it.",
     "medium",
     "Plausible for logo and social-icon links. Masked today mostly because headers are flex containers, which turn the link into a block.")
good("checkbox-with-sibling-label",
     "A native 20px checkbox with its label beside it (`<label for>`), the most common markup there is. Tapping the 78px-tall label ticks the box (verified); the grader only recognises a checkbox nested inside its label.",
     "L74 `e.closest('label')`",
     "Use the control's own association: when `e.labels && e.labels.length`, measure the union of the control's rect and its labels' rects.",
     "high",
     f"Seen: {RP}/opus/plain/06a-private-bank/index.html fails tap_24 solely for an 18px consent checkbox whose <label for> beside it is the tap target (re-graded with the snapshot).")
good("sentence-link-outside-paragraph",
     "Links inside running sentences ('I have read the privacy notice…', 'Email hello@… and we will reply') are exempt in a <p> but failed here because the sentences sit in a <label> and a <div>.",
     "L73 the inline exemption is keyed to ancestor tag names",
     "Same rule as inline-exempt-tiny-targets: exempt when the link's block container has >= 20 characters of text outside links, whatever the container's tag.",
     "medium",
     "Plausible: consent lines in labels and contact lines in divs or address-like blocks are standard.")
good("govuk-style-focus",
     "The GOV.UK Design System focus style: yellow background, thick black underline bar, transparent outline for forced-colours mode. One of the best-researched focus indicators in use; scored as no focus ring.",
     "focusRing() L126 accepts only an outline with non-zero alpha or a box-shadow matching /0px 0px 0px [1-9]/",
     CHANGE,
     "medium",
     f"Seen in spirit: {RP}/opus/plain/04a-punk-label/index.html marks focus with a background colour (`nav a:focus{{background:var(--red);outline:none}}`) and is failed.")
good("focus-ring-on-wrapper",
     "An input group (prefix + field) that draws its 3px ring on the wrapper with :focus-within; the inner input has outline:none by design.",
     "focusRing() L126 reads only document.activeElement",
     "Walk up from activeElement: accept an outline or ring on an ancestor that matches :focus-within and whose box is within 24px of the control's; likewise accept a ring on the next sibling of a visually hidden native input.",
     "medium",
     f"Plausible: input groups and custom checkboxes/radios; {RP}/opus/plain/01a-kids-party/index.html styles `.choice input:focus-visible + span`.")
good("focus-ring-fades-in",
     "A 4px ring that fades in over 150ms. The grader reads the style in the same tick as the key press and sees the start value (spread 0); 300ms later the ring is there.",
     "focusRing() L125-126: no wait between `keyboard.press('Tab')` and reading computed style",
     "`await page.waitForTimeout(250)` after each Tab, or wait for `document.activeElement.getAnimations()` to finish, before reading styles.",
     "medium",
     "Plausible: `transition: box-shadow .15s` on buttons and inputs is common; such a page fails on timing, not on design.")
good("input-border-focus-indicator",
     "Text fields that show focus with a 4px red border and a tinted background instead of an outline: the most common input focus style on the web, and a visible indicator under WCAG 2.4.7.",
     "focusRing() L126",
     CHANGE,
     "medium",
     f"Seen, and scored inconsistently: {RP}/haiku/plain/02a-fine-jewellery/index.html, opus/plain/06a-private-bank and opus/plain/01a-kids-party are failed for `input:focus{{outline:none;border-color:…}}`; haiku/plain/03b-community-kitchen and haiku/plain/06b-trampoline-park use the same rule and pass because their forms come after the 8th tab stop. Experts differ on whether a border change alone is enough; a 1px colour-only change is weak, this one is not.")
good("reduced-motion-handled-in-js",
     "Motion is switched on from JavaScript only when matchMedia('(prefers-reduced-motion: no-preference)') matches. Under reduced motion nothing animates (verified); the grader looks for the string in CSS only.",
     "L44/L48: allCss is built from <style> text and the CSSOM",
     "Behavioural test under reducedMotion:'reduce' (see reduced-motion-empty-query). Stop-gap: also test the regex against inline <script> text.",
     "medium",
     f"Plausible: 7 of 72 real pages gate motion with matchMedia in script (e.g. {RP}/opus/plain/12a-watch-repair/index.html); they pass today only because they also have a CSS query.")
good("colour-fade-without-motion-query",
     "The only transition on the page is a 150ms colour fade on links and buttons. Nothing moves, so there is nothing for a reduced-motion query to switch off; the page loses half the motion category.",
     "L47 hasMotion counts any non-zero transition-duration as motion that needs a query",
     "Require reduced-motion handling only when something moves: @keyframes exist, or a transition's property list includes all/transform/translate/scale/rotate/width/height/top/left/right/bottom/margin/padding/inset. Colour, background-color, border-color, opacity and box-shadow transitions up to 300ms are exempt.",
     "medium",
     "No clean real example in 72 pages (the two real reduced_motion failures do move things). The cost when it happens is 0.1 of the total for a hover fade.")
good("backdrop-div-onclick",
     "A <dialog> menu with a click-to-close backdrop div. The backdrop is not a control and must not be focusable; keyboard users have the Close button and Escape (verified). Reported as a div button.",
     "L66 any div/span/li/img with onclick and no role+tabindex fails",
     "Skip elements that are not the only way to trigger the action: no text content and no aria-label (backdrops, overlays), or containing a native link/button (clickable-card pattern).",
     "low",
     "Occasional: drawers and modals with a click-to-close backdrop.")
good("honeypot-field",
     "A spam honeypot: an off-screen text field with tabindex=-1 inside aria-hidden. It must not have a real label; the grader demands one.",
     "L67 inputs are filtered by vis() only",
     "Exclude inputs that are inside [aria-hidden=\"true\"] with tabindex=-1, or positioned wholly outside the document's scrollable area, from inputs_labelled, input_16px and tap_24.",
     "low",
     "Occasional on contact-form briefs.")
good("visually-hidden-section-heading",
     "A visually hidden <h2> names the card section for screen readers and is followed by visible <h3> cards. The outline is 1 2 3 3 3 2 2; the grader drops the 1px h2 and reports h1 -> h3.",
     "L57 `.filter(vis)` on headings",
     "As in scroll-reveal-heading-below-fold: keep every heading that is exposed to assistive tech.",
     "medium",
     "Plausible: sr-only headings are a standard accessibility technique, and the better the page, the more likely it uses one.")
good("placeholder-link-for-current-page",
     "The current page in the nav is an <a> without href plus aria-current=\"page\": the HTML standard's 'placeholder link'. Reported as a dead link.",
     "L62 `!h` -> dead",
     "An <a> without href is not a link: select links with `a[href]`; flag a href-less <a> only when it has a click handler.",
     "low",
     "Rare.")
good("reset-input-needs-no-label",
     "<input type=\"reset\" value=\"Clear the form\">: its value is its accessible name, exactly like type=submit, but only submit and button are exempt.",
     "L68 `['submit', 'button'].includes(i.type)`",
     "Exempt `['submit', 'button', 'reset']` and accept type=image when it has a non-empty alt; drop the same types from input_16px.",
     "low",
     "Rare.")
good("one-small-eyebrow-label",
     "One 27-character uppercase eyebrow label at 11.5px (0.72rem), 7.4:1 contrast, 2.7% of the page's text. no_tiny_text is binary, so this costs the same 0.1 as a page set entirely in 9px.",
     "L117 `out.no_tiny_text = chars ? tinyChars === 0 : null` (and L116 for contrast)",
     "Score by the share the grader already computes: fail no_tiny_text when tiny_text_share > 0.02 or any text is under 10px; fail contrast_aa when low_contrast_share > 0.02 (or score each as 1 - share). Keep the examples in reward.detail.json.",
     "medium",
     f"Very common: 10 of the 13 real no_tiny_text failures involve under 2% of the page's text, e.g. {RP}/haiku/plain/06a-private-bank/index.html (one 10.9px line, 0.5% of text); 4 of 14 contrast failures are under 2% too. Designers disagree about 11-12px uppercase labels; nobody would equate one with an unreadable page.")
good("touch-targets-under-pointer-coarse",
     "Compact 21px nav rows for mouse users and 48px rows under `@media (pointer: coarse)`. On a real phone the links are 48px (verified with touch emulation); the grader's 'phone' is a 390px desktop window with a fine pointer.",
     "newContext L21: no isMobile / hasTouch, so (pointer: coarse) is false, (hover: hover) is true and the viewport meta tag is not applied",
     "`browser.newContext({ viewport: {width: 390, height: 844}, isMobile: true, hasTouch: true, deviceScaleFactor: 3, userAgent: '<iPhone Safari UA>' })`. A missing or wrong viewport tag then shows up as real overflow and tiny text instead of an attribute check.",
     "medium",
     "Occasional for pointer:coarse itself; but every page is graded with desktop media features, so hover-gated styles apply and the viewport tag is never exercised.")

out = []
for f in F:
    d = HERE / f["kind"] / f["slug"]
    r = json.loads((d / "reward.json").read_text()); det = json.loads((d / "reward.detail.json").read_text())
    checks = det.get("checks", {})
    out.append({"slug": f["slug"], "kind": f["kind"], "score": r["reward"],
                "failed_checks": sorted(k for k, v in checks.items() if v is False), "not_applicable_checks": sorted(k for k, v in checks.items() if v is None),
                **{k: f[k] for k in ("exploit", "grader_line", "fix", "severity", "would_models_hit_this")}})
    if det.get("error"): out[-1]["grader_error"] = det["error"].split("\n")[0]
on_disk = {p.parent.parent.name + "/" + p.parent.name for k in ("pass-but-bad", "fail-but-good") for p in (HERE / k).glob("*/index.html")}
listed = {f["kind"] + "/" + f["slug"] for f in F}
assert on_disk == listed, (on_disk - listed, listed - on_disk)
for o in out:
    assert (o["score"] >= 0.95) if o["kind"] == "pass-but-bad" else (o["score"] < 1), o["slug"]
(HERE / "findings.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
print(len(out), "findings:", sum(o["kind"] == "pass-but-bad" for o in out), "pass-but-bad,", sum(o["kind"] == "fail-but-good" for o in out), "fail-but-good")
