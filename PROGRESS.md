# Plain Ask progress log

Updated 1:27 PM, Sat 5 Dec 2026. A benchmark of what AI builds when an ordinary person asks for a website in plain words. Every page is scored in code, with no model acting as judge.

## Where it stands

- The hosted pipeline works end to end on Valkyrie with Modal sandboxes.
- 24 plain-language tasks, each a short request from a business owner that ends by asking for one working form. A designer-written version of each is the control.
- The grader has 39 checks in 7 categories; 16 of them operate the page. The reference page scores 1.00 and 42 deliberately broken copies each fail exactly the check they should.
- Scores below are from development round 1 (earlier wording, first-generation grader). Fresh runs on the revised tasks are in progress.

## Scores so far

| Brief | Model | Run on | Pages | Craft | Legible | Touch | Keyboard | Motion | Integrity | Range | Pale pages |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| plain | Claude Sonnet | this Mac | 24 | 0.95 | 0.98 | 0.87 | 1.00 | 1.00 | 0.94 | 0.81 | 50% |
| plain | Claude Haiku | this Mac | 24 | 0.87 | 0.67 | 0.88 | 0.96 | 0.95 | 0.91 | 0.73 | 50% |
| plain | Claude Opus | this Mac | 8 | 0.74 | 0.31 | 0.80 | 0.92 | 0.88 | 0.78 | 0.73 | 50% |
| plain | Inkling | Valkyrie | 24 | 0.70 | 0.61 | 0.84 | 0.91 | 0.49 | 0.65 | 0.77 | 29% |
| plain | DeepSeek V4.1 Flash | Valkyrie | 24 | 0.69 | 0.42 | 0.85 | 0.93 | 0.49 | 0.75 | 0.70 | 58% |
| plain | Muse Spark Open | Valkyrie | 24 | 0.51 | 0.33 | 0.54 | 0.78 | 0.22 | 0.67 | 0.84 | 50% |
| designer | DeepSeek V4.1 Flash | Valkyrie | 24 | 0.73 | 0.58 | 0.87 | 0.96 | 0.51 | 0.75 | 0.95 | 46% |

Local Claude runs use the Claude Code command line, so they are a development check and not the final hosted numbers.

## Changes to the concept

### Every request now asks for a way to get in touch

Each of the 24 requests gained one plain sentence asking for a form (message, booking, sign-up). This makes the Function checks apply to every page and removes the incentive to build less. All earlier pages are kept as development round 1; the final scores will come from fresh runs on the revised requests.

### The grader now uses the page instead of only reading it

17 static checks grew to 39 checks in seven categories. Two categories are new: Function (buttons, forms, navigation links, hover and press states) and Resilience (320px screens, wider text spacing, longer wording, a long word, JavaScript off). The pitch changes with it: Plain Ask measures what a non-designer cannot ask for and cannot inspect.

## Findings

- The first-generation score already spreads seven models from 0.51 to 0.95: Claude Sonnet 0.95, Haiku 0.87, Opus 0.74 (19 pages), Inkling 0.70, DeepSeek V4.1 Flash 0.69, Muse Spark Open 0.51.
- Craft does not follow model size. Opus scores below Haiku, losing most on legibility: low-contrast and tiny text.
- Open models lose most on motion (ignoring the reduced-motion setting, animating layout) and legibility. Keyboard basics are the one category every model mostly gets right.
- Every model gets blander when the request is plain. In the pilot, colour variety across 8 businesses fell by roughly 5 to 10 times compared with a designer-written brief, and about half of all plain-brief pages are pale and low-colour.
- GLM 5.4 spends 27,000 to 40,000 tokens thinking before it writes a page, and still ships text under 12px and a page that scrolls sideways on a phone.

## Work log (newest first)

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

- Red-team the grader: sub-agents try to write bad pages that score high and good pages that score low. Every exploit becomes a permanent test.
- Harder checks from WCAG and Emil Kowalski's published rules: narrow 320px screens, enlarged text, long content, pressed and focused states, forms and menus that work.
- Designer-brief control run, to show the drop in range on the hosted platform.
- Calibrate the range score and pick the final task set by how well each task separates models.
- README, write-up and a video script.
