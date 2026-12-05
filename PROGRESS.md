# Plain Ask progress log

Updated 5:00 PM, Sat 5 Dec 2026. A benchmark of what AI builds when an ordinary person asks for a website in plain words. Every page is scored in code, with no model acting as judge.

## Where it stands

- Public repository: github.com/megany128/plain-ask. It holds the tasks, grader, self-test, red-team pages, agent, run scripts, results, the results explorer and this log as PROGRESS.md.
- Ten models have 24 pages each on the plain ask and on the savvy ask, all scored by one frozen copy of the grader.
- The grader has 38 scored checks in six categories and six more that are reported only. The reference page scores 1.00, and each deliberately broken copy fails exactly the check it should.
- The grader has been attacked by a red team (62 pages) and audited against 39 real pages by hand. Every false alarm found by reading real failures is listed in the work log with its fix.
- The results explorer (docs/index.html in the repository) opens every score to the page and the reasons behind it.

## Scores: round 2 (revised tasks, current grader)

| Brief | Model | Run on | Pages | Craft | Defects per page | Legible | Touch | Keyboard | Integrity | Function | Resilience | Range |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| plain | Claude Opus 5.5 | this Mac | 24 | 0.94 | 2.17 | 0.93 | 0.96 | 0.99 | 0.99 | 0.86 | 0.92 | 0.79 |
| plain | Claude Sonnet 5.5 | this Mac | 24 | 0.94 | 2.42 | 0.99 | 0.98 | 1.00 | 1.00 | 0.75 | 0.90 | 0.68 |
| plain | Claude Haiku 5.5 | this Mac | 24 | 0.92 | 2.67 | 0.84 | 0.96 | 1.00 | 0.97 | 0.85 | 0.92 | 0.66 |
| plain | Claude Fable 5.2 | this Mac | 24 | 0.92 | 2.83 | 0.89 | 0.94 | 1.00 | 1.00 | 0.86 | 0.85 | 0.82 |
| plain | DeepSeek V4.1 Flash | Valkyrie | 24 | 0.89 | 3.33 | 0.77 | 0.94 | 0.98 | 0.85 | 0.93 | 0.88 | 0.65 |
| plain | Inkling | Valkyrie | 24 | 0.86 | 4.71 | 0.83 | 0.92 | 0.99 | 0.91 | 0.82 | 0.67 | 0.76 |
| plain | Kimi K3 | Valkyrie | 24 | 0.80 | 6.42 | 0.64 | 0.86 | 0.91 | 0.94 | 0.83 | 0.66 | 0.84 |
| plain | Muse Spark Open | Valkyrie | 24 | 0.79 | 6.92 | 0.69 | 0.77 | 0.93 | 0.92 | 0.72 | 0.72 | 0.76 |
| plain | GLM 5.4 | Valkyrie | 24 | 0.77 | 7.42 | 0.58 | 0.81 | 0.85 | 0.93 | 0.80 | 0.67 | 0.78 |
| plain | Qwen 3.8 Max | Valkyrie | 24 | 0.77 | 7.29 | 0.52 | 0.76 | 0.87 | 0.97 | 0.78 | 0.71 | 0.77 |
| savvy | Claude Fable 5.2 | this Mac | 24 | 0.97 | 1.25 | 1.00 | 1.00 | 1.00 | 1.00 | 0.86 | 0.93 | 0.77 |
| savvy | Claude Opus 5.5 | this Mac | 24 | 0.96 | 1.46 | 0.99 | 0.99 | 0.99 | 1.00 | 0.83 | 0.98 | 0.65 |
| savvy | Claude Haiku 5.5 | this Mac | 24 | 0.96 | 1.54 | 0.98 | 1.00 | 1.00 | 1.00 | 0.83 | 0.94 | 0.49 |
| savvy | DeepSeek V4.1 Flash | Valkyrie | 24 | 0.96 | 1.58 | 0.92 | 0.98 | 0.98 | 0.97 | 0.89 | 0.98 | 0.62 |
| savvy | Claude Sonnet 5.5 | this Mac | 24 | 0.95 | 2.12 | 1.00 | 1.00 | 1.00 | 1.00 | 0.71 | 0.98 | 0.55 |
| savvy | Kimi K3 | Valkyrie | 24 | 0.93 | 2.46 | 0.90 | 0.98 | 1.00 | 1.00 | 0.86 | 0.86 | 0.67 |
| savvy | Muse Spark Open | Valkyrie | 24 | 0.90 | 3.46 | 0.82 | 0.95 | 1.00 | 1.00 | 0.81 | 0.83 | 0.43 |
| savvy | Inkling | Valkyrie | 24 | 0.90 | 3.71 | 0.84 | 0.94 | 0.96 | 0.99 | 0.75 | 0.89 | 0.55 |
| savvy | GLM 5.4 | Valkyrie | 24 | 0.89 | 4.08 | 0.83 | 0.92 | 0.97 | 0.98 | 0.83 | 0.82 | 0.76 |
| savvy | Qwen 3.8 Max | Valkyrie | 24 | 0.85 | 4.92 | 0.63 | 0.88 | 0.94 | 0.98 | 0.90 | 0.80 | 0.72 |

## Scores: round 1 (development: earlier wording, first-generation grader)

| Brief | Model | Run on | Pages | Craft | Legible | Touch | Keyboard | Integrity | Range |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| plain | Claude Sonnet 5.5 | this Mac | 24 | 0.95 | 0.98 | 0.87 | 1.00 | 0.94 | 0.81 |
| plain | Claude Haiku 5.5 | this Mac | 24 | 0.87 | 0.67 | 0.88 | 0.96 | 0.91 | 0.73 |
| plain | GLM 5.4 | Valkyrie | 24 | 0.76 | 0.35 | 0.69 | 0.99 | 0.86 | 0.77 |
| plain | Claude Opus 5.5 | this Mac | 8 | 0.74 | 0.31 | 0.80 | 0.92 | 0.78 | 0.73 |
| plain | Kimi K3 | Valkyrie | 24 | 0.72 | 0.31 | 0.69 | 0.90 | 0.86 | 0.83 |
| plain | Inkling | Valkyrie | 24 | 0.70 | 0.61 | 0.84 | 0.91 | 0.65 | 0.77 |
| plain | DeepSeek V4.1 Flash | Valkyrie | 24 | 0.69 | 0.42 | 0.85 | 0.93 | 0.75 | 0.70 |
| plain | Qwen 3.8 Max | Valkyrie | 24 | 0.66 | 0.23 | 0.57 | 0.99 | 0.78 | 0.78 |
| plain | Muse Spark Open | Valkyrie | 24 | 0.51 | 0.33 | 0.54 | 0.78 | 0.67 | 0.84 |
| designer | DeepSeek V4.1 Flash | Valkyrie | 24 | 0.73 | 0.58 | 0.87 | 0.96 | 0.75 | 0.95 |
| designer | Inkling | Valkyrie | 24 | 0.71 | 0.43 | 0.86 | 0.97 | 0.72 | 0.86 |
| designer | Muse Spark Open | Valkyrie | 24 | 0.54 | 0.17 | 0.61 | 0.85 | 0.68 | 0.86 |

Claude models ran through the Claude Code command line on this Mac (no API key for Valkyrie); the open models ran one-shot on Valkyrie with Modal. All pages are scored by the same grader.

## Changes to the concept

### Two arms, not three

The benchmark is the plain ask and the savvy ask. The designer brief and a second wording of the savvy sentence are control sets, kept out of the headline.

### A third arm, the savvy ask, makes the benchmark's claim measurable

The plain score is what an ordinary person gets. The savvy score is what the same person gets if they add one sentence asking for accessibility and edge cases. The gap is the cost of not knowing to ask. The designer brief stays as a side result about looks.

### Third-generation grader

Contrast from pixels, real phone emulation, WCAG-exact tap targets, partial credit by share of text, a minimum-content gate, and style-only rules moved to a reported list. 37 scored checks in six categories.

### Every request now asks for a way to get in touch

Each of the 24 requests gained one plain sentence asking for a form (message, booking, sign-up). This makes the Function checks apply to every page and removes the incentive to build less. All earlier pages are kept as development round 1; the final scores will come from fresh runs on the revised requests.

### The grader now uses the page instead of only reading it

17 static checks grew to 39 checks in seven categories. Two categories are new: Function (buttons, forms, navigation links, hover and press states) and Resilience (320px screens, wider text spacing, longer wording, a long word, JavaScript off). The pitch changes with it: Plain Ask measures what a non-designer cannot ask for and cannot inspect.

## Findings

- Nobody gets a clean page by default. Of 240 pages built from plain requests, one passes every check. An ordinary person gets between 2.2 defects per page (Claude Opus 5.5) and 7.4 (GLM 5.4).
- One sentence closes part of the gap for every model. Adding "make sure it's accessible and works well on phones, and test all the edge cases" raises all ten scores; for nine the 95% interval excludes zero. The gap is about 0.02 for the strongest models and 0.09 to 0.13 for the four weakest.
- Asking never closes all of it. With the savvy sentence, 8 of 240 pages are clean and models still ship 1.2 to 4.9 defects per page.
- What asking fixes: pages with no contrast failures (34% on the plain ask, 72% on the savvy ask), layouts that survive one long word (64% to 82%), pages readable with JavaScript off (73% to 90%), form fields that do not make an iPhone zoom (79% to 97%).
- What asking does not fix: feedback when you press a button (28% of pages, then 24%), hover feedback (82%, then 81%), navigation links that land under a sticky header (87% both times). Models hear "accessible" and get more defensive, but not more responsive.
- The pages also look more alike under the savvy ask. A fingerprint of each page's look shows a model's 24 sites are closer to one another for all ten models (mean range 0.75 to 0.62). This is sameness, not a verdict on whether visitors would like them more or less.
- It is the asking, not the length. Nine models given long designer-written briefs with no request for care scored 0.85 on craft, the same as on the plain ask.
- The gap does not hang on one wording. A second savvy sentence with none of the same key words raised all three models it was tried on (by 0.02, 0.04 and 0.12).
- The grader gives nearly the same answer in the Valkyrie sandbox as on a laptop: 1,530 of 1,554 check results identical on 48 pages. The sandbox is about 0.01 stricter, on layout stress checks.

## Work log (newest first)

### 4:55 PM: Taste judge considered and left out

Megan asked whether the savvy ask also changes how good a page looks to a person. A blind model judge was drafted and stopped before any result was used. It would not move any judging criterion, it would put a model-judged number next to an all-code grader, and it needs human picks to validate in the last hour. The claim "care costs character" went further than the data, so it now says only that the pages look more alike.

Decision: No judge. State the open question in the limits.

### 4:35 PM: Final numbers, parity and controls

Final re-score complete; every score is from the frozen grader. On Valkyrie the reference page scores 100% on all 24 frozen tasks. Parity: 48 pages graded in the Modal sandbox and on this Mac agree on 1,530 of 1,554 check results (mean 0.913 against 0.922); the differences are layout stress checks. Second wording: Haiku +0.02, DeepSeek +0.04, Muse +0.12, all with intervals that exclude zero. Designer-brief control: mean craft 0.85 against 0.85 on the plain ask.

### 4:30 PM: Designer brief demoted from an arm to a control

Megan's point: the eval is the craft grader on two versions of the request, plain and savvy. The designer brief is not needed for that. It is removed from the explorer, the tables and the video, and kept as one control result: a much longer designer-written brief did not raise craft, so the gap comes from asking for care and not from saying more. The share of pale pages is no longer reported.

Decision: Two arms. Controls are labelled as controls.

### 4:27 PM: Grader frozen

The full self-test passes: the reference page scores 1.00 and all 54 deliberately broken copies fail exactly the check they target and nothing else. The frozen task sets are published to Valkyrie (plain@4, savvy@2). All published numbers come from re-grading saved pages with this one copy of the grader.

### 4:20 PM: The explorer gets a guided example and thumbnails of every page

The explorer now opens on one request from start to finish (the request, the page from the plain ask next to the page from the savvy ask, and the reason for every lost point), and has a section with a thumbnail of every page so the look of a model's 24 sites can be compared at a glance.

### 4:15 PM: Robustness: the savvy ask in different words

To test whether the gap hangs on one wording, Haiku, DeepSeek and Muse were run again with a second sentence that shares none of the key words ("I want everyone to be able to use it, including on a phone, so please check your work carefully for anything that doesn't work").

### 4:10 PM: Moving-text check narrowed after reading its failures

The check for moving text without a pause control applied to 26 plain pages. Reading them showed most were real tickers, but four were slow decoration: a seal rotating once in two minutes, labels bobbing a few pixels. Experts would not agree those need a pause button, so the check now counts only text that travels about 10px a second or faster.

Decision: A check is scored only where the sources agree. 98 affected pages re-scored.

### 4:00 PM: Modal spend check

$101 of $250 used. The savvy and designer runs cost about $6 each, more than the $2 to $3 estimated. One parity run (about $6) remains.

Decision: No further model runs beyond the parity check.

### 4:00 PM: Plain against savvy, all ten models: the direction holds

Plain scores: Opus 0.94, Sonnet 0.94, Haiku 0.92, Fable 0.92, DeepSeek 0.89, Inkling 0.86, Kimi 0.80, Muse 0.79, GLM 0.77, Qwen 0.77. The savvy sentence raises all ten (gaps +0.01 to +0.13, nine intervals exclude zero). Weaknesses to state: the four Claude models are within 0.02 on the plain ask; they ran through a different harness; the savvy ask is one wording; part of the larger gap on weaker models is headroom.

Decision: Keep the three-arm design. Headline with defects per page and the paired gap.

### 3:50 PM: Length gate was zeroing real pages

The rule that a page under 120 words is not a website scored four real pages 0 (rave and tea-house pages of 100 to 106 words from Sonnet and DeepSeek). The gate is now 40 words. DeepSeek's plain score moved from 0.85 to 0.89 and Sonnet's savvy score from 0.91 to 0.95.

Decision: A gate exists to catch empty answers, not short pages. 40 words.

### 3:00 PM: First read of plain against savvy (partial data)

On the four Claude models the savvy sentence changes behaviour in a consistent way. Pages get more defensive: long words stop breaking layouts (Sonnet 65% to 100% of pages), phone navigation is reachable more often, tap targets and input types improve. At the same time the models drop interaction feedback: pages with a pressed-button style fall from 9 to 0 for Haiku and 5 to 1 for Opus, and Sonnet's pages with hover styles fall from 9 to 3. The two effects roughly cancel, so the overall gap is small (about +0.02).

Decision: Wait for all ten models before calling it.

### 3:05 PM: Savvy pages were being punished for being careful: two more false alarms

Comparing plain against savvy check by check showed Opus losing contrast points under the savvy ask. The cause was the grader, not Opus: savvy pages add a hidden "skip to content" link for keyboard users, and the grader was judging that hidden link as unreadable text. Separately, a fixed "See deal" bar was covering readable text in the full-page picture the contrast check uses. Both fixed: text parked off the page or cut away by its box is not judged, and every contrast failure now gets a second look with the text scrolled to the middle of the screen. A real catch survived the second look: Opus set a cream link on a cream form.

Decision: The re-score was restarted with these fixes. This version is the freeze candidate.

### 2:55 PM: Seven false alarms fixed by reading real failures

Before trusting the new scores I read the reasons the grader gave on real pages. Seven were wrong and are fixed: (1) it filled in hidden spam-trap fields like a bot, so careful Haiku forms silently dropped the message and were marked as giving no answer; (2) links inside closed FAQ sections were read as having no name; (3) a logo that links to the top of the page was called a dead link; (4) a '#' link with a working script was called dead without being clicked; (5) a form that is honestly hidden when JavaScript is off, with a notice in its place, was counted as lost content; (6) a hidden radio button whose focus ring is drawn on its label was marked as having no focus ring; (7) phones zoom out to fit a page that is too wide, which hid sideways scrolling from the grader. Three of these were penalising the more careful pages.

Decision: Rule kept from here on: no score is reported until I have read a sample of the failures behind it.

### 2:40 PM: Page audit finished: 39 real pages reviewed by hand

A sub-agent reviewed 39 real pages against the first grader. Biggest finding, matching the red team: the old contrast check was measuring a median of 9.5% of the text. It listed 30 kinds of defect the old grader missed. The most common: unreadable low-contrast text (18 pages), section headings landing under a sticky header (12), phone navigation hidden with no menu (5), text that never stops scrolling (5), content invisible without JavaScript (4, all Opus). It also found 11 false alarms in 90 failed checks. Its report is in `runs/audit/`.

Decision: The rebuilt grader already covers the top four. Added from the audit: pinch zoom switched off now fails the viewport check (WCAG 1.4.4, and Kowalski agrees).

### 2:20 PM: New arm: the savvy ask

Megan's challenge: if a designer brief barely changes the score, the benchmark measures default build quality, not anything specific to an ordinary person. She is right, and the designer brief was the wrong control because it adds taste words, not requests for care. New third arm: the same plain request plus one sentence, "One more thing: please make sure it's accessible and works well on phones, and test all the edge cases so that nothing on it is broken." Each model now gets a plain score, a savvy score and the gap between them. The gap is the cost of not knowing to ask.

Decision: Three arms: plain (the benchmark), savvy (what knowing to ask buys), designer (what taste words buy). All 10 models are being run on savvy.

### 2:10 PM: Grader rebuilt: third generation

Changes that came out of the red team: contrast is now measured from pixels (hide the text, photograph the page, sample the colour behind every run of text) and judges 100% of visible text; the phone pass is real phone emulation with touch; tap targets follow WCAG 2.5.8 exactly, including its spacing exception; contrast and tiny text give half credit when at most 5% of characters fail; a page with under 40 words scores 0; style-only rules (heading order, `transition: all`, layout keyframes, hover gating, 44px targets, autocomplete) are reported but not scored. 37 scored checks in six categories.

Decision: A check is scored only if a visitor could notice the failure and the published sources agree on it.

### 2:05 PM: Red team finished: 62 pages built to fool the grader

A sub-agent wrote 37 bad pages that scored 1.00 on the first grader and 25 good pages that lost points. The worst hole: pages with smooth scrolling (68 of 72 real pages) had only about 5% of their text checked for contrast. Others: a full-screen overlay that blocks every tap, placeholder links, labels with no text, a hidden main heading, navigation links too small to tap. All 62 pages are kept in `grader/redteam/` as permanent tests.

Decision: Each hole that real models could fall into was fixed; the rest are listed as known limits.

### 1:45 PM: Two false alarms found and fixed in the keyboard checks

The first hosted run of the new grader failed focus checks on most pages. Cause: pages that use smooth scrolling were measured before the scroll finished, and inputs that show focus with a border change were counted as having no focus indicator. The check now waits for scrolling to stop and accepts any visible change of outline, ring, border, background or underline. The button check also retries a button that did nothing after the others have been clicked, so a minus button at zero is not called dead.

### 1:50 PM: Round 1 complete: nine models, and the designer control for three

First-generation grader, earlier wording. Craft: Claude Sonnet 0.95, Haiku 0.87, GLM 5.4 0.76, Opus 0.74, Kimi K3 0.72, Inkling 0.70, DeepSeek V4.1 Flash 0.69, Qwen 3.8 Max 0.66, Muse Spark Open 0.51. With a designer-written brief the same three open models score almost the same craft (0.73, 0.71, 0.54 against 0.69, 0.70, 0.51), but their colour spread across businesses is about twice as wide. So craft is a property of the model, and the plain request is what mutes the design.

Decision: Keep craft as the headline and report range as the cost of asking plainly.

### 1:35 PM: Public GitHub repository created

One commit with the tasks, grader, reference page, self-test, agent and scripts. Run outputs stay out of the repository until the final results are in, so the history stays small.

### 1:15 PM: Budget set for Modal

Used so far: $24.94 of $250 ($21.71 model tokens, $3.23 sandboxes). Saved pages are re-scored on this Mac for free while the grader changes. One final hosted run happens after the grader is frozen. Target total is about $110.

### 1:25 PM: Self-test passes: 42 broken pages, each fails exactly its own check

The first full run exposed one real grader bug (the button check counted its own scrolling as the button doing something) and five test pages that were not actually broken. Both kinds are fixed. One check, autocomplete on contact fields, was moved to report-only because WCAG asks for it and Kowalski's forms guide turns it off by default.

### 1:30 PM: Every task now asks for one working form

Checks that do not apply are left out of a page's score, so a model could score higher by building less: Claude Sonnet built a form on only 12 of 24 pages and skipped every form check on the rest. Each request now ends with a plain sentence such as 'Families should also be able to send us a message through the site.' A page without a form fails that check.

Decision: Close the build-less loophole in the tasks instead of in the scoring.

### 1:00 PM: Two sub-agents started

One is red-teaming the grader: writing bad pages that score high and good pages that score low. The other is reviewing about 30 real model pages as a design engineer would, listing defects the grader misses and any false alarms.

### 1:05 PM: Second-generation grader drafted: 17 checks became 36

New checks use the page instead of only reading it. They tab through it, open the phone menu, click every button, submit the form empty and filled, follow navigation links, shrink the screen to 320px, widen the text spacing, lengthen the headings, switch JavaScript off and ask for reduced motion. Each new check is tied to a WCAG 2.2 criterion or a published rule from Emil Kowalski's design engineering skills. The reference page passes all 36. A self-test of 42 deliberately broken pages is running now.

Decision: Add two categories, Function and Resilience, so strong models still have room to differ.

### 1:10 PM: First hosted scores: three open models finished

On the first-generation grader, DeepSeek V4.1 Flash scores 0.69, Inkling 0.70 and Muse Spark Open 0.51, against 0.95 for Claude Sonnet. All 72 pages built. Muse Spark fails most on motion and legibility. GLM 5.4, Qwen 3.8 Max and Kimi K3 are still writing; they think for much longer per page.

Decision: The benchmark separates models clearly even before the harder checks: 0.51 to 0.95 across seven models.

### 12:50 PM: Hosted run of six models started

DeepSeek V4.1 Flash, GLM 5.4, Muse Spark Open, Inkling, Qwen 3.8 Max and Kimi K3, each on all 24 plain tasks, six pages at a time. Expected cost is roughly $35 to $60 of Modal credit, most of it Kimi K3 and GLM thinking tokens.

Decision: Run everything now so the grader can be tuned against ten models instead of three.

### 12:45 PM: GLM 5.4 test passed

Two pages built and graded on Valkyrie, scoring 0.74 on average. Neither answer was cut off after raising the output limit to 64,000 tokens.

## Queue

- Final tables and explorer from the frozen grader.
- Write-up and video script with exact numbers.
- Final commit and push.
