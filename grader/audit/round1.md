# Audit round 1: what snap-v1 misses and where it is wrong

39 pages (haiku 9, sonnet 9, opus 10, deepseek 3, inkling 3, muse 2, plus 3 fable extras), v1 scores 0.32 to 1.00. Each was loaded in headless
Chromium at 390, 320 and 1280px, tabbed both ways, nav links clicked, forms submitted empty and filled, reduced motion emulated, JavaScript off;
contrast measured from pixels; phone screenshots of all 39 read by eye. Evidence per page: `round1.json`. Pages moved to `runs/dev1/` mid-audit.

## Biggest finding: contrast_aa is mostly not running
snap-v1 calls `scrollIntoView` and reads positions in the same tick. With `html{scroll-behavior:smooth}` (125 of 144
generated pages) the page has not moved yet, so everything below the first screen is skipped as off-screen.
Median share of characters the grader measured: 9.5%; 30 of 39 pages under 20%; opus 02a 0% (opacity-0 reveal text is
skipped too). The 6 pages without smooth scrolling got 61-92%. Where it did measure it was right: 0 contrast false alarms.

## Missed defect classes, ranked (uncontested)
| # | class | pages | haiku/sonnet/opus/other | basis | check |
|---|---|---|---|---|---|
| 1 | low_contrast_text_unmeasured | 18 | 5/1/7/5 | WCAG 1.4.3 | force instant scroll, scroll through once to trigger reveals, pixel fallback for gradient/alpha backgrounds, report coverage |
| 2 | anchor_lands_under_sticky_header | 12 | 4/1/4/3 | ui-polish.md "Scroll Margins" | click each in-page nav link, measure how much of the target heading a fixed/sticky bar covers |
| 3 | form_fake_success | 9 | 4/0/1/4 | no WCAG number; a status message must be true | fill, submit; fail on "thank you / received / sent" with no request, no mailto, no disclosure |
| 4 | phone_nav_links_hidden_no_menu | 5 | 1/1/2/1 | WCAG 1.4.10 | nav links visible at 1280 must be visible at 390 or appear after clicking a menu button |
| 5 | scrolling_text_no_pause | 5 | 0/0/3/2 | WCAG 2.2.2 | infinite transform animation on a text track, still moving after 5s, no pause |
| 6 | content_invisible_without_js | 4 | 0/0/4/0 | marketing.md "No scroll animations" | load with JS off, fail if 10%+ of text stays at opacity 0 |
| 7 | focus_hidden_under_sticky_bar | 3 | 1/1/1/0 | WCAG 2.4.11 | full tab walk forwards and backwards, hit-test the focused element |
| 8 | focus_lands_on_hidden_controls | 3 | 1/0/2/0 | touch-accessibility.md "Tab Order" | same walk: focused element off-screen, zero size or opacity 0 |
| 9 | page_scrolls_sideways_at_320 | 2 | 0/1/0/1 | WCAG 1.4.10 | repeat no_h_overflow at 320 |
| 10 | text_clipped_by_overflow_hidden | 2 | 0/0/0/2 | WCAG 1.4.10 | text rects past a non-scrolling overflow:hidden ancestor (body{overflow-x:hidden} hides it from scrollWidth) |
| 11 | input_wrong_type | 2 | 0/2/0/0 | forms-controls.md "Input Types" | label says email or phone, type is text |
| 12 | single pages | 1 each | | | form throws on submit (opus 05b, duplicate id), zoom disabled (deepseek 09a), Google Fonts requests (inkling 11a), word split mid-heading at 320 (deepseek 09a, seen by eye only), no focus style past the 8th stop (opus 04b) |

## Contested or convention-only (measured, but need a decision before scoring)
no_press_state 28 (no :active rule; judged from CSS only), tap_targets_under_44px 18 (AA floor is 24; sonnet 7 of 9), hover_effects_not_gated 17
(0 of 39 pages gate any hover; 17 have ungated hover that moves or lifts), mobile menu without Escape or no-JS fallback 14, smooth scroll under
reduced motion 10, sticky bar over 20% of a 320x568 screen 8, decorative infinite loops 8, small nav/footer links exempted by tap_24's inline rule 8
(spacing not measured), no autocomplete on personal fields 6 (WCAG 1.3.5 says add it, forms-controls.md says turn it off), body text under 16px on
phone 6, no `<main>` 6, lines over 95 characters at 1280 4, text overlapping text 2, symbol-only names 2.
## False alarms: 11 of 90 failed checks
- no_dead_links, 6: three are `href="#"` links whose onclick works when clicked (haiku 07a reveals a note, inkling 11a
  changes its label, muse 04a shows a toast); three are only the logo `href="#"` (sonnet 03a, opus 02b, inkling 07b).
- focus_ring, 2: opus 01a draws focus on the sibling of a hidden radio (`input:focus-visible + span`), clearly visible;
  haiku 02b shows focus by border colour (contested: weak but visible).
- reduced_motion, 2 (contested): deepseek 10a and 06b have only 0.15-0.25s hover transitions; the check is a string match.
- tap_24, 1 (contested): opus 02a "Back to top" 113x18 stands alone (WCAG 2.5.8 spacing exception, judged by eye).
- Real: every contrast, heading_order, one_h1, no_tiny_text, input_16px and inputs_labelled flag I looked at.
## (a) Does the score order match expert judgement?
Partly. Grader score against my penalty for uncontested missed defects: Spearman -0.45 over 39 pages, so lower-scored
pages do have more unseen problems, and by model both orders agree (grader mean sonnet 0.95, haiku 0.86, opus 0.77).
18 of 39 pages carry a high-severity defect the grader did not see (haiku 5, opus 7, inkling 3, muse 2, deepseek 1, sonnet 0).
The top of the scale is not trustworthy: 14 pages score 1.00 with missed-defect penalties from 0 to 8, and four of them
(all haiku) have a high-severity miss. Five pairs where I disagree (grader prefers the first, I prefer the second):
1. haiku 01a 1.00 vs sonnet 12a 0.875: haiku has 243 characters at 1.9-2.8:1, a fake order confirmation, a 156px sticky
   header and 4 of 5 nav jumps hiding the heading; sonnet 12a's faults are 18px-tall nav links and a small input.
2. haiku 01a 1.00 vs opus 01a 0.72 (same brief): opus sends the order by mailto and says so, under a 73px header; part
   of its loss is a focus_ring false alarm. (opus has its own unseen faults: 113 low-contrast characters, 4 of 6 nav links hidden on phones.)
3. inkling 12b 0.93 vs opus 01b 0.80: inkling's H1 is cut off at 390 and 320 and 4 of 4 nav jumps hide the heading;
   opus 01b has low-contrast section labels and an honest form.
4. inkling 11a 0.88 vs sonnet 03a 0.85: inkling clips the score column, its H1 glitches unreadably and it calls Google
   Fonts; sonnet 03a lost points to a logo `href="#"` and 23px-tall buttons (it does hide 3 of 5 nav links on phones).
5. muse 07b 0.75 vs opus 02b 0.70: muse scrolls sideways at 320, pins a 136px header, hides the heading on 5 of 5 jumps
   and fakes a sign-up; opus 02b has low-contrast star ratings, a ticker and one hidden focus stop.
## (b) Six changes that would most improve the benchmark
1. Repair contrast_aa coverage (instant scroll, reveal pass, pixel fallback, coverage floor). 18 pages; opus 7 of 10.
2. Form outcome test: submit a filled form, fail fake success and thrown errors. haiku 4 of 9, opus 2 of 10, sonnet 0.
3. Anchor landing test for sticky headers. haiku 4, opus 4, sonnet 1.
4. Content visible with JavaScript off (scroll-reveal). opus 4 of 10 and no other model: the strongest model fails it.
5. Phone nav reachable (links hidden at 390 with no menu button). opus 2, sonnet 1, haiku 1, fable 1.
6. Full keyboard walk, both directions, every stop (focus under sticky bars, focus on hidden controls). opus 3, haiku 2, sonnet 1.
Next in line: a 320px pass (sideways scroll, clipped text), pause for scrolling text (opus 3), click before calling a link dead.
## Not verified
Real-device behaviour (input zoom, sticky hover) and press feedback were read from CSS, not observed. Desktop screenshots were
read for a subset only. Spacing around sub-24px links was not measured. fable and opus 05b/12a were graded with snap-v1 for this audit.
