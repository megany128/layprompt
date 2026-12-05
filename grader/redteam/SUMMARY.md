# Red-team of the Plain Ask grader (snapshot `snap-v1.mjs`)

**62 reproducible fixtures, each graded with the snapshot: 37 pass-but-bad (all score 1.0) and 25 fail-but-good
(0.90-0.96, plus one that crashes the grader to 0).** Each is `_base/` (1.0, all 17 checks applicable) with one thing
changed; `findings.json` has the score, faulty line and code-level fix. `evidence/` confirms in the browser that the bad
pages are broken and the good techniques work (60/60) and surveys the 72 real Haiku/Sonnet/Opus pages (now under
`runs/dev1/local/`). After hardening, `PLAIN_ASK_GRADER=/path/to/grade.mjs python3 regrade.py` should print FIXED throughout.

## Top 8 fixes, ranked by how much trust they buy

1. **Scroll instantly, and report how much text was judged.** 68 of 72 real pages set `scroll-behavior: smooth`, which
   makes the grader's `scrollIntoView()` asynchronous: contrast_aa judged a median **5%** of their text. One word
   (`behavior: 'instant'`) raises that to 78% and flips 9 real pages pass->fail, 2 n/a->fail, 4 n/a->pass. Then scroll in
   real steps before grading so reveal-on-scroll content (15 real pages) has appeared.
2. **Measure contrast from pixels; never skip.** "Unknown, not judged" is the biggest dodge (background-image, text-shadow,
   opacity, pointer-events, aria-hidden, transparent fill: 6 fixtures at 1.0 with unreadable text) and also causes false
   failures (background painted by ::before or a pointer-events:none layer, `color-scheme: dark`). Two clipped screenshots
   per text rect, text hidden vs shown, settle both. 35 of 72 real pages paint backgrounds with pseudo-elements.
3. **Score by share, not all-or-nothing.** 10 of the 13 real no_tiny_text failures and 4 of the 14 contrast failures involve
   under 2% of the page's text, yet cost the same 0.1 as an unreadable page. The shares are already computed.
4. **Stop rewarding absence.** A one-sentence page scores 1.0 (9 checks n/a); a page whose controls cannot be reached by
   keyboard gets keyboard 1.0; 18 of 24 Sonnet pages drop the whole motion category. Add a content floor, fail focus_ring
   when controls exist but Tab reaches none, and down-weight a category with one applicable check.
5. **Grade as a phone, at several widths, in both colour schemes.** The context is a 390px desktop window: fine pointer, no
   touch, viewport tag unused. 9 real pages scroll sideways at 320px (the WCAG reflow width); one is caught. Use
   `isMobile` + `hasTouch`, run overflow at 320/390/430/1280, rerun legibility with `colorScheme: 'dark'`, and do not
   announce automation (a page that repairs itself when `navigator.webdriver` is true scores 1.0).
6. **Check that things work, not that they exist.** Add a hit test (`elementFromPoint` at each target's centre), a
   click-has-an-effect test for buttons and forms, a hidden-text share, and stricter link rules. Today an invisible overlay
   that blocks every tap, a loader that never leaves, dead buttons and `href="[privacy policy link]"` (real: opus
   09b-hospice) all pass. Make presence checks semantic: non-empty labels, a visible h1, a valid lang, zoom not disabled.
7. **Focus: every stop, and a visible change.** Only the first 8 stops are read: the same `input:focus{outline:none}` rule
   fails 3 real pages and passes 3 others, by form position. A permanent hairline box-shadow counts as a ring, while
   GOV.UK-style, `:focus-within` wrapper, border and fade-in indicators are failed. Compare focused with unfocused rendering
   after 250ms on all stops, and require the focused element to be visible (real: opus 02a tabs into a hidden menu).
8. **Tap targets: measure what is tappable; exempt only links inside sentences.** 19 real pages escape tap_24 because their
   nav links sit in `<li>`; the same links outside `<li>` fail. Meanwhile a checkbox beside its `<label for>` (real: opus
   06a-private-bank), a 48px pseudo-element hit area and a link around a 40px logo are failed. Use `el.labels`, descendant
   rects and a hit-area probe; exempt on "has sibling text", not on ancestor tag.

Also: wrap `decodeURIComponent` (a `%` in a link fragment zeroes a perfect page); accept `#top` and a logo's `#` (6 real
pages fail no_dead_links only for that); and read motion from behaviour (a `reducedMotion: 'reduce'` context,
`document.getAnimations()`, a two-screenshot diff). Today an empty `@media` block passes while four animations run, and
inline styles, `element.animate()`, requestAnimationFrame, nested rules and `transition: all var(--t)` read as "no motion".

## Checks to remove or make report-only (experts would not agree)
- **heading_order**: a skipped level is an axe "best practice", not a WCAG failure. Of 9 real failures, 4 are aside or
  footer headings and 1 is a false positive (h2 at opacity 0 before its reveal). Report-only.
- **no_transition_all**: a performance lint with no visitor-facing harm on a static page, and unreliable as built.
- **reduced_motion as written**: also fails a 150ms colour fade, which moves nothing. Report-only until it measures motion.
- **no_tiny_text at exactly 12px, binary**: 11-11.5px uppercase eyebrow labels are an accepted convention; make it a share.
- **focus_ring's mechanism test** (outline or 0-offset box-shadow on the element itself): keep the check, drop the mechanism.
- **img_alt**: applied to 0 of 72 real pages (no `<img>`; models draw inline SVG). Check SVG names instead.
- **no_div_buttons**: fires only on inline `onclick=`; no real page trips it. Replace with listener detection or drop.

## Surprises
- The largest hole needed no adversary: nearly every real page triggers it by itself (fix 1).
- Hardening reorders models: under fix 1 alone Haiku goes from 15 to 8 contrast passes, Sonnet 23 to 22, Opus 6 to 9.
- Models already write real links, headings and reduced-motion blocks; the fragile checks mostly punish good pages.
