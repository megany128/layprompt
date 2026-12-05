# Plain Ask

**What does an AI build when an ordinary person asks for a website in plain words, and nobody checks the details?**

Most people who ask an AI for a website are not designers. They write one or two sentences ("I run a funeral home in a small town, can you make me a website?"), they cannot tell a focus ring from a tap target, and they will not notice that the phone menu never opens until a customer tells them. Plain Ask measures the part of design quality those people cannot ask for and cannot inspect.

Each task is a short request from a business owner. The model returns one self-contained page. The grader then **uses** the page the way a design engineer would in review: it tabs through it, opens the phone menu, clicks every button, submits the form empty and filled, follows the navigation links, shrinks the screen, widens the text spacing, lengthens the headings, switches JavaScript off and asks for reduced motion. Every check is code. No model judges anything.

<!-- RESULTS:START -->
<!-- RESULTS:END -->

## Why this is different from existing design benchmarks

| Existing work | What it covers | What Plain Ask adds |
| --- | --- | --- |
| Accessibility linting of generated pages (axe-based suites) | Static rules on the markup | Behaviour: the grader operates the page (keyboard, menu, form, anchors, 320px, text spacing, longer text, no JavaScript, reduced motion) |
| Design Creativity Bench (Kombai, 2026) | Originality and range, scored with a trained embedding model against human designers | A plain-language arm: how much range survives when the request has no design vocabulary, measured with transparent code fingerprints |
| Screenshot-and-judge benchmarks | An LLM or VLM rates the look | No judge model. Every point is a reproducible measurement tied to a written rule |

## The tasks

24 businesses, from a monster truck rally to a silent retreat (`briefs/businesses.json`). Each request exists in three versions:

| Arm | The request | What it answers |
| --- | --- | --- |
| **plain** (the benchmark) | How the owner would ask: two or three sentences, no design words, ending with a plain ask for a way to get in touch. | What does an ordinary person get? |
| **savvy** | The plain request plus one sentence: "One more thing: please make sure it's accessible and works well on phones, and test all the edge cases so that nothing on it is broken." | What does knowing to ask buy? |
| **designer** | The same job briefed by a designer, with audience, tone and visual direction. | What do taste words buy? |

The three arms share the grader and the sandbox. The plain score is the headline. The gap between plain and savvy is the cost of not knowing what to ask for, which is the part of the result that is specific to a non-expert. The designer arm is a control for looks.

Every instruction ends with the same line: save a single `index.html`, inline CSS and JavaScript, no network requests.

## The grader

`grader/grade.mjs` renders the page in headless Chromium inside the task sandbox, as a phone (390px, touch) and as a desktop (1280px). It runs 37 scored checks in six categories. The score for a page is the mean of its category scores; a check that does not apply (no images, no motion, no menu) is left out, not counted as passed. A page with fewer than 120 words is not a website for the request and scores 0. The dataset score is the mean over tasks.

| Category | What it asks | Checks |
| --- | --- | --- |
| Legibility | Can you read it? | contrast measured from pixels, tiny text, clipped text, line length |
| Touch | Does it work on a phone? | sideways scroll, viewport, tap targets (WCAG 2.5.8), input zoom, navigation reachable |
| Keyboard | Does it work without a mouse? | focus visible at every stop, focus never lost, real buttons, labels, named controls, menu state |
| Integrity | Is the document sound? | dead links, one heading, language, title, landmark, alt text, no network, no script errors |
| Function | Does everything do something? | form present, buttons work, form answers, empty form refused, anchors land, input types, hover and press states |
| Resilience | Does it survive real conditions? | 320px, wider text spacing, longer wording, one long word, JavaScript off, reduced motion |

`grader/checks.json` lists every check with the rule it comes from. The sources are WCAG 2.2 and the published design engineering rules of Emil Kowalski (`emilkowalski/skills`, MIT).

Six more checks are **reported but not scored**, because they are style advice with no failure a visitor can see, or because the sources disagree: heading order, `transition: all`, layout keyframes, hover behind `@media (hover: hover)`, 44px targets (AAA), and `autocomplete` (WCAG 1.3.5 asks for it; Kowalski's forms guide says to turn it off most of the time).

A second, separate number, **range**, comes from a design fingerprint taken at desktop width (colour, lightness, type size and weight, corner radius, density, heading style). It measures how different a model's pages for unrelated businesses are from one another. It is reported next to craft and never mixed into it, because there is no single right answer for how a page should look.

### Why you can trust it

1. **A reference page scores 1.00.** `oracle/index.html` is deliberately plain. A perfect score needs no visual flair, only care.
2. **Every check has a broken twin.** `grader/selftest/run.py` breaks the reference page one way at a time. Each twin must fail exactly the check it targets and nothing else.
3. **It was attacked.** `grader/redteam/` holds 62 pages written to fool the first grader in both directions: bad pages that scored 1.00 and good pages that lost points. `regrade.py` there re-runs them against the current grader. The holes that real models could fall into were fixed; the rest are listed under Limits.
4. **It was audited against real pages by hand.** `grader/audit/` is a review of 39 real model pages: 30 kinds of defect the first grader missed and 11 false alarms. The biggest finding (contrast was being measured on a median of 9.5% of the text) led to measuring contrast from pixels.
5. **The reasons behind the scores were read.** Before any number was reported, a sample of the failures on real pages was checked by hand; `PROGRESS.md` lists each false alarm found this way and the fix.
6. **Stress checks only count new damage.** A page that already scrolls sideways at 390px is not penalised again at 320px.
7. **A person's blind picks agree with it.** See Results.

## Run it

Requirements: the Valkyrie CLI (`valk`), a sandbox provider (we used Modal), and an OpenAI-compatible endpoint for each model.

```bash
python3 scripts/build_tasks.py                       # builds tasks/plain, tasks/savvy and tasks/designer from briefs/
valk dataset push plain-ask/plain ./tasks/plain
valk agent push ./agents/one_shot
# reference solution: should score 100%
valk run start --agent oracle --dataset plain-ask/plain --provider modal --follow
# a model (the key is a Valkyrie secret; the base URL is any OpenAI-compatible endpoint)
./scripts/hosted_run.sh plain-glm-5.4 zai-org/GLM-5.4 https://YOUR-ENDPOINT/v1
```

`agents/one_shot` makes one chat-completions call with the task text and no system prompt, tools or retries on content, so the score reflects the model and not a harness.

Local checks, no sandbox needed (`npm i playwright` in `grader/` first):

```bash
python3 grader/selftest/run.py          # broken twins of the reference page, each must fail exactly one check
python3 scripts/regrade.py v3           # re-grade every saved page with the current grader
```

## Layout

```
briefs/businesses.json   the 24 businesses, both versions of each request
scripts/build_tasks.py   builds the Harbor task folders
tasks/{plain,savvy,designer}/  task.toml, instruction.md, tests/, environment/Dockerfile, solution/solve.sh, metric.py
grader/                  grade.mjs, checks.json, test.sh, Dockerfile, selftest/, redteam/, audit/
agents/one_shot/         the single-call agent
oracle/index.html        the reference page
results/                 scores for every model and arm (score.json, rewards.jsonl)
docs/                    results explorer: open docs/index.html, select any score to see the page and the reasons
PROGRESS.md              the build log: every decision, false alarm and fix, in order
```

## Limits

- One page type (a small-business site) and one output format (a single HTML file). No multi-page apps or frameworks.
- Code checks measure whether a page is well built, not whether it is beautiful or right for the business. Range is a proxy for sameness, not for taste.
- The longer-text and long-word checks assume the owner will replace the placeholder wording, which is the normal fate of a generated page.
- Thresholds (95 characters a line, 24px targets, 11px text) follow the cited rules where they give a number and are stated in `checks.json` where they do not.
- A single file with no network cannot send a form anywhere, so the form checks test that the page validates and answers, not that a message arrives.
- Known holes left open, each with a page in `grader/redteam/`: a dark colour scheme is not graded (1 of 96 pages we looked at had one), headings faked with styled divs, text scaled down with a transform, lines that overlap, and pages built to sit exactly on a threshold.
- The Claude models were run through the Claude Code command line on a laptop, not through Valkyrie, because we had no API key for them. Their pages are scored by the same grader.

## Credits

Check rules draw on WCAG 2.2 (W3C) and on Emil Kowalski's design engineering skills (MIT, © 2026 Emil Kowalski). Built for the Frontier AI Evals hackathon at Cornell, Design track, on Vals AI's Valkyrie with Modal sandboxes.
