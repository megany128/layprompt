# Plain Ask progress log

Updated 3:00 PM, Sat 5 Dec 2026. A benchmark of what AI builds when an ordinary person asks for a website in plain words. Every page is scored in code, with no model acting as judge.

## Where it stands

- Public repository: github.com/megany128/plain-ask. It holds the tasks, grader, self-test, red-team pages, agent, run scripts and this log as PROGRESS.md.
- The hosted pipeline works end to end on Valkyrie with Modal sandboxes.
- 24 businesses, three versions of each request: plain (the benchmark), savvy (plain plus one sentence asking for accessibility and edge cases) and designer (a designer-written brief).
- The grader has 37 scored checks in six categories and six more that are reported only. The reference page scores 1.00, and each deliberately broken copy fails exactly the check it should.
- The grader has been attacked by a red team (62 pages) and audited against 39 real pages by hand.

## Scores: round 2 (revised tasks, current grader)

No scored runs yet.

## Scores: round 1 (development: earlier wording, first-generation grader)

| Brief | Model | Run on | Pages | Craft | Legible | Touch | Keyboard | Integrity | Range | Pale pages |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| plain | Claude Sonnet | this Mac | 24 | 0.95 | 0.98 | 0.87 | 1.00 | 0.94 | 0.81 | 50% |
| plain | Claude Haiku | this Mac | 24 | 0.87 | 0.67 | 0.88 | 0.96 | 0.91 | 0.73 | 50% |
| plain | GLM 5.4 | Valkyrie | 24 | 0.76 | 0.35 | 0.69 | 0.99 | 0.86 | 0.77 | 54% |
| plain | Claude Opus | this Mac | 8 | 0.74 | 0.31 | 0.80 | 0.92 | 0.78 | 0.73 | 50% |
| plain | Kimi K3 | Valkyrie | 24 | 0.72 | 0.31 | 0.69 | 0.90 | 0.86 | 0.83 | 42% |
| plain | Inkling | Valkyrie | 24 | 0.70 | 0.61 | 0.84 | 0.91 | 0.65 | 0.77 | 29% |
| plain | DeepSeek V4.1 Flash | Valkyrie | 24 | 0.69 | 0.42 | 0.85 | 0.93 | 0.75 | 0.70 | 58% |
| plain | Qwen 3.8 Max | Valkyrie | 24 | 0.66 | 0.23 | 0.57 | 0.99 | 0.78 | 0.78 | 25% |
| plain | Muse Spark Open | Valkyrie | 24 | 0.51 | 0.33 | 0.54 | 0.78 | 0.67 | 0.84 | 50% |
| designer | DeepSeek V4.1 Flash | Valkyrie | 24 | 0.73 | 0.58 | 0.87 | 0.96 | 0.75 | 0.95 | 46% |
| designer | Inkling | Valkyrie | 24 | 0.71 | 0.43 | 0.86 | 0.97 | 0.72 | 0.86 | 62% |
| designer | Muse Spark Open | Valkyrie | 24 | 0.54 | 0.17 | 0.61 | 0.85 | 0.68 | 0.86 | 50% |

Local Claude runs use the Claude Code command line, so they are a development check and not the final hosted numbers.

## Changes to the concept

### A third arm, the savvy ask, makes the benchmark's claim measurable

The plain score is what an ordinary person gets. The savvy score is what the same person gets if they add one sentence asking for accessibility and edge cases. The gap is the cost of not knowing to ask. The designer brief stays as a side result about looks.

### Third-generation grader

Contrast from pixels, real phone emulation, WCAG-exact tap targets, partial credit by share of text, a minimum-content gate, and style-only rules moved to a reported list. 37 scored checks in six categories.

### Every request now asks for a way to get in touch

Each of the 24 requests gained one plain sentence asking for a form (message, booking, sign-up). This makes the Function checks apply to every page and removes the incentive to build less. All earlier pages are kept as development round 1; the final scores will come from fresh runs on the revised requests.

### The grader now uses the page instead of only reading it

17 static checks grew to 39 checks in seven categories. Two categories are new: Function (buttons, forms, navigation links, hover and press states) and Resilience (320px screens, wider text spacing, longer wording, a long word, JavaScript off). The pitch changes with it: Plain Ask measures what a non-designer cannot ask for and cannot inspect.

## Findings

- Round 1 spreads nine models from 0.51 to 0.95 on craft, and the order does not follow model size or price: Claude Opus scores below Haiku, and Kimi K3, the most expensive open model, sits mid-table.
- Craft belongs to the model, not the brief. A designer-written brief leaves craft almost unchanged for all three models tested (within 0.04).
- The plain request mutes the design. Colour spread across the 24 businesses is roughly half as wide under plain requests as under designer briefs, for every model tested.
- Sticky headers are a common trap: on Muse Spark Open, 64% of pages with navigation land the section heading underneath the header.
- Inkling asks for web fonts on 29% of pages although the task says no network requests.
- GLM 5.4 spends 27,000 to 40,000 tokens thinking before it writes a page, and still ships text under 12px and pages that scroll sideways on a phone.

## Work log (newest first)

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

Changes that came out of the red team: contrast is now measured from pixels (hide the text, photograph the page, sample the colour behind every run of text) and judges 100% of visible text; the phone pass is real phone emulation with touch; tap targets follow WCAG 2.5.8 exactly, including its spacing exception; contrast and tiny text give half credit when at most 5% of characters fail; a page with under 120 words scores 0; style-only rules (heading order, `transition: all`, layout keyframes, hover gating, 44px targets, autocomplete) are reported but not scored. 37 scored checks in six categories.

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

- Read the plain-versus-savvy result critically and decide whether the new arm holds up.
- Blind-pick page for Megan.
- Freeze the grader, final hosted run on all three arms.
- Results section, write-up and video script.
