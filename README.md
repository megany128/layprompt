# LayPrompt

**What does an AI build when an ordinary person asks for a website in plain words, and nobody checks the details?**

**[Read the write-up](WRITEUP.md)** for the story in two minutes. **[Open the results explorer](https://megany128.github.io/layprompt/)**: one worked example, the leaderboard, and every score with the page and the reasons behind it.

Most people who ask an AI for a website are not designers. They write one or two sentences ("I run a funeral home in a small town, can you make me a website?"), they cannot tell a focus ring from a tap target, and they will not notice that the phone menu never opens until a customer tells them. LayPrompt measures how well built the site is: whether a visitor can read it, use it on a phone, use it with a keyboard, and get a response from every button, link and form. That is the part those people cannot ask for and cannot inspect. It does not measure how good the site looks.

Each task is a short request from a business owner. The model returns one self-contained page. The grader then **uses** the page the way a design engineer would in review: it tabs through it, opens the phone menu, clicks every button, submits the form empty and filled, follows the navigation links, shrinks the screen, widens the text spacing, lengthens the headings, switches JavaScript off and asks for reduced motion. Every check is code. No model judges anything.

<!-- RESULTS:START -->
## Results

**In short.** 10 models each built 24 small-business websites from a plain request. Scores run from 0.77 to 0.94. 1 of 240 pages passes every check; a page has between 2.2 and 7.4 defects on average, depending on the model. One added sentence asking for accessibility and tested edge cases raises the score of 10 of 10 models, by 0.01 to 0.13; for 9 the 95% interval excludes zero. It still leaves 1.2 to 4.9 defects a page, and 8 of 240 pages are clean. The same sentence makes the pages look more alike: range falls for 10 of 10 models (mean 0.75 to 0.62).

### Plain ask: the benchmark

Craft is the mean score over 24 pages (1.00 = the page fails nothing). The interval is a 95% bootstrap interval over businesses. Defects is the mean number of checks a page fails.

| Model | Craft | 95% interval | Defects per page | Clean pages | Legible | Touch | Keyboard | Integrity | Function | Resilience |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Claude Opus 5.5 † | **0.94** | 0.93 to 0.95 | 2.2 | 1 of 24 | 0.93 | 0.96 | 0.99 | 0.99 | 0.86 | 0.92 |
| Claude Sonnet 5.5 † | **0.94** | 0.93 to 0.95 | 2.4 | 0 of 24 | 0.99 | 0.98 | 1.00 | 1.00 | 0.75 | 0.90 |
| Claude Haiku 5.5 † | **0.92** | 0.91 to 0.94 | 2.7 | 0 of 24 | 0.84 | 0.96 | 1.00 | 0.97 | 0.85 | 0.92 |
| Claude Fable 5.2 † | **0.92** | 0.91 to 0.94 | 2.8 | 0 of 24 | 0.89 | 0.94 | 1.00 | 1.00 | 0.86 | 0.85 |
| DeepSeek V4.1 Flash | **0.89** | 0.87 to 0.91 | 3.3 | 0 of 24 | 0.77 | 0.94 | 0.98 | 0.85 | 0.93 | 0.88 |
| Inkling | **0.86** | 0.84 to 0.88 | 4.7 | 0 of 24 | 0.83 | 0.92 | 0.99 | 0.91 | 0.82 | 0.67 |
| Kimi K3 | **0.80** | 0.78 to 0.83 | 6.4 | 0 of 24 | 0.64 | 0.86 | 0.91 | 0.94 | 0.83 | 0.66 |
| Muse Spark Open | **0.79** | 0.75 to 0.83 | 6.9 | 0 of 24 | 0.69 | 0.77 | 0.93 | 0.92 | 0.72 | 0.72 |
| GLM 5.4 | **0.77** | 0.74 to 0.81 | 7.4 | 0 of 24 | 0.58 | 0.81 | 0.85 | 0.93 | 0.80 | 0.67 |
| Qwen 3.8 Max | **0.77** | 0.74 to 0.79 | 7.3 | 0 of 24 | 0.52 | 0.76 | 0.87 | 0.97 | 0.78 | 0.71 |

† Run with the Claude Code command line on a laptop (no API key for Valkyrie); same tasks, same grader. All other models ran on Valkyrie with Modal.

### What knowing to ask buys: plain against savvy

The savvy ask adds one sentence asking for accessibility, phones and tested edge cases. The gap is paired by business; an interval that excludes zero is marked.

| Model | Plain | Savvy | Gap | 95% interval | Defects per page, plain to savvy |
| --- | --- | --- | --- | --- | --- |
| Claude Opus 5.5 | 0.94 | 0.96 | +0.02 * | +0.01 to +0.04 | 2.2 to 1.5 |
| Claude Sonnet 5.5 | 0.94 | 0.95 | +0.01 * | +0.00 to +0.02 | 2.4 to 2.1 |
| Claude Haiku 5.5 | 0.92 | 0.96 | +0.03 * | +0.02 to +0.05 | 2.7 to 1.5 |
| Claude Fable 5.2 | 0.92 | 0.97 | +0.04 * | +0.03 to +0.06 | 2.8 to 1.2 |
| DeepSeek V4.1 Flash | 0.89 | 0.96 | +0.06 * | +0.04 to +0.09 | 3.3 to 1.6 |
| Inkling | 0.86 | 0.90 | +0.04 | -0.00 to +0.07 | 4.7 to 3.7 |
| Kimi K3 | 0.80 | 0.93 | +0.13 * | +0.10 to +0.16 | 6.4 to 2.5 |
| Muse Spark Open | 0.79 | 0.90 | +0.11 * | +0.07 to +0.15 | 6.9 to 3.5 |
| GLM 5.4 | 0.77 | 0.89 | +0.12 * | +0.08 to +0.15 | 7.4 to 4.1 |
| Qwen 3.8 Max | 0.77 | 0.85 | +0.09 * | +0.05 to +0.13 | 7.3 to 4.9 |

### Robustness: the savvy ask in different words

To check that the gap does not hang on one wording, three models were run again with a second sentence that shares none of its key words: "Also, I want everyone to be able to use it, including on a phone, so please check your work carefully for anything that doesn't work."

| Model | Plain | Savvy (first wording) | Savvy (second wording) | Gap, second wording | 95% interval |
| --- | --- | --- | --- | --- | --- |
| Claude Haiku 5.5 | 0.92 | 0.96 | 0.94 | +0.02 * | +0.01 to +0.03 |
| DeepSeek V4.1 Flash | 0.89 | 0.96 | 0.93 | +0.04 * | +0.01 to +0.07 |
| Muse Spark Open | 0.79 | 0.90 | 0.92 | +0.12 * | +0.09 to +0.16 |

### Checks on the grader

- **Reference solution.** On Valkyrie the reference page scores 100% on all 24 frozen tasks.
- **Sandbox against laptop.** 48 pages graded inside the Modal sandbox on Valkyrie and again on a laptop with the same `grade.mjs`: mean score 0.913 against 0.922, 1530 of 1554 individual check results identical, largest difference on one page 0.07. The differences are concentrated in the layout stress checks (320px, one long word, wider text spacing), which we attribute to the different fonts installed in the Linux sandbox and on a Mac; we did not verify that cause. The sandbox is the stricter of the two.

### Looks: what asking does to variety

Range is how different a model's pages for unrelated businesses are from one another, from a design fingerprint (colour, lightness, type size and weight, corner radius, density, heading style). 0 is one template for every business. It is reported next to craft and never mixed into it.

| Model | Range, plain | Range, savvy |
| --- | --- | --- |
| Claude Opus 5.5 | 0.79 | 0.65 |
| Claude Sonnet 5.5 | 0.68 | 0.55 |
| Claude Haiku 5.5 | 0.66 | 0.49 |
| Claude Fable 5.2 | 0.82 | 0.77 |
| DeepSeek V4.1 Flash | 0.65 | 0.62 |
| Inkling | 0.76 | 0.55 |
| Kimi K3 | 0.84 | 0.67 |
| Muse Spark Open | 0.76 | 0.43 |
| GLM 5.4 | 0.78 | 0.76 |
| Qwen 3.8 Max | 0.77 | 0.72 |

### Control: is the gap only a longer prompt?

9 models were also given a designer-written brief for each business, several times longer and more specific than the savvy ask, with audience, tone and visual direction but no request for care. Mean craft was 0.85 on the plain ask and 0.85 on the designer brief; it rose for 4 of 9 models. Saying more does not buy craft. Asking for care does. (Scores for these runs are in `results/designer/`.)

Every number opens to its page and its reasons in the [explorer](https://megany128.github.io/layprompt/) (`docs/index.html`).

<!-- RESULTS:END -->

### What asking fixes, and what it doesn't

Share of pages that pass a check completely, plain ask then savvy ask, across all ten models:

| Check | Plain | Savvy |
| --- | --- | --- |
| No text below AA contrast | 34% | 72% |
| Survives one long word | 64% | 82% |
| Readable with JavaScript off | 73% | 90% |
| Inputs at 16px or more | 79% | 97% |
| Respects reduced motion | 70% | 94% |
| Has a main landmark | 80% | 100% |
| Buttons react when pressed | 28% | 24% |
| Hover styles kept off touch screens | 82% | 81% |
| Navigation links land clear of a sticky header | 87% | 87% |

Asked to be careful, models get more defensive but not more responsive: the checks about feedback do not move. With the savvy ask, 8 of 240 pages pass every check.

## Why this is different from existing design benchmarks

| Existing work | What it covers | What LayPrompt adds |
| --- | --- | --- |
| Accessibility linting of generated pages (axe-based suites) | Static rules on the markup | Behaviour: the grader operates the page (keyboard, menu, form, anchors, 320px, text spacing, longer text, no JavaScript, reduced motion) |
| Design Creativity Bench (Kombai, 2026) | Originality and range, scored with a trained embedding model against human designers | The non-designer's request, and a transparent code fingerprint that shows what asking for care does to variety |
| Screenshot-and-judge benchmarks | An LLM or VLM rates the look | No judge model. Every point is a reproducible measurement tied to a written rule |
| Benchmarks that fix one prompt per task | A score for one way of asking | The request is the experiment: the same job asked plainly and asked with care, so the score separates what a model does by default from what it can do when told |

## The tasks

24 businesses, from a monster truck rally to a silent retreat (`briefs/businesses.json`). Each request exists in two versions:

| Arm | The request | What it answers |
| --- | --- | --- |
| **plain** (the benchmark) | How the owner would ask: two or three sentences, no design words, ending with a plain ask for a way to get in touch. | What does an ordinary person get? |
| **savvy** | The plain request plus one sentence: "One more thing: please make sure it's accessible and works well on phones, and test all the edge cases so that nothing on it is broken." | What does knowing to ask buy? |

Both arms share the grader and the sandbox. The plain score is the headline. The gap between plain and savvy, paired by business, is the cost of not knowing what to ask for, which is the part of the result that is specific to a non-expert.

Two control sets back this up and are not part of the benchmark. `tasks/savvy2` repeats the savvy ask in different words on three models, to check the gap does not hang on one wording. `tasks/designer` gives the same jobs as long designer-written briefs with no request for care, to check the gap is not just the effect of a longer prompt.

(The benchmark was built under the working name Plain Ask, so the Valkyrie datasets and some script variables are still called `plain-ask`.)

Every instruction ends with the same line: save a single `index.html`, inline CSS and JavaScript, no network requests.

## The grader

`grader/grade.mjs` renders the page in headless Chromium inside the task sandbox, as a phone (390px, touch) and as a desktop (1280px). It runs 38 scored checks in six categories. The score for a page is the mean of its category scores; a check that does not apply (no images, no motion, no menu) is left out, not counted as passed. A page with fewer than 40 words is not a website for the request and scores 0. The dataset score is the mean over tasks.

| Category | What it asks | Checks |
| --- | --- | --- |
| Legibility | Can you read it? | contrast measured from pixels, tiny text, clipped text, line length, travelling text can be paused |
| Touch | Does it work on a phone? | sideways scroll, viewport, tap targets (WCAG 2.5.8), input zoom, navigation reachable |
| Keyboard | Does it work without a mouse? | focus visible at every stop, focus never lost, real buttons, labels, named controls, menu state |
| Integrity | Is the document sound? | dead links, one heading, language, title, landmark, alt text, no network, no script errors |
| Function | Does everything do something? | form present, buttons work, form answers, empty form refused, anchors land, input types, hover and press states |
| Resilience | Does it survive real conditions? | 320px, wider text spacing, longer wording, one long word, JavaScript off, reduced motion |

`grader/checks.json` lists every check with the rule it comes from. The sources are WCAG 2.2 and the published design engineering rules of Emil Kowalski (`emilkowalski/skills`, MIT).

Six more checks are **reported but not scored**, because they are style advice with no failure a visitor can see, or because the sources disagree: heading order, `transition: all`, layout keyframes, hover behind `@media (hover: hover)`, 44px targets (AAA), and `autocomplete` (WCAG 1.3.5 asks for it; Kowalski's forms guide says to turn it off most of the time).

A second, separate number, **range**, comes from a design fingerprint taken at desktop width (colour, lightness, type size and weight, corner radius, density, heading style). It measures how different a model's pages for unrelated businesses are from one another: 0 is one template for every business. It is reported next to craft and never mixed into it, because there is no single right answer for how a page should look.

### Why you can trust it

1. **A reference page scores 1.00.** `oracle/index.html` is deliberately plain. A perfect score needs no visual flair, only care.
2. **Every check has a broken twin.** `grader/selftest/run.py` breaks the reference page one way at a time. Each twin must fail exactly the check it targets and nothing else.
3. **It was attacked.** `grader/redteam/` holds 62 pages written to fool the first grader in both directions: bad pages that scored 1.00 and good pages that lost points. `regrade.py` there re-runs them against the current grader: the frozen grader closes 46 of the 62, and the 16 still open are listed in `grader/redteam/results.json`. The holes that real models could fall into were fixed; the rest are listed under Limits.
4. **It was audited against real pages by hand.** `grader/audit/` is a review of 39 real model pages: 30 kinds of defect the first grader missed and 11 false alarms. The biggest finding (contrast was being measured on a median of 9.5% of the text) led to measuring contrast from pixels.
5. **The reasons behind the scores were read.** Before any number was reported, a sample of the failures on real pages was checked by hand; `PROGRESS.md` lists each false alarm found this way and the fix.
6. **Stress checks only count new damage.** A page that already scrolls sideways at 390px is not penalised again at 320px.
7. **It gives the same answer in the sandbox and on a laptop.** `scripts/parity.py` compares the scores written inside the Modal sandbox with a local re-grade of the same pages; the result is in `results/parity.json` and under Results.

## Rerun the results with one command

```bash
./scripts/rerun.sh
```

This re-grades all 480 published pages (`docs/p/`, exactly as the models wrote them) with the frozen grader and rebuilds the tables above. It needs node and python3, installs Playwright into `grader/` on first run, and takes about an hour at four browsers. `./scripts/rerun.sh 4 plain/kimi-k3` does one model in a few minutes.

## Run it on a new model

Requirements: the Valkyrie CLI (`valk`), a sandbox provider (we used Modal), and an OpenAI-compatible endpoint for each model.

```bash
python3 scripts/build_tasks.py                       # builds the task folders from briefs/
valk dataset push plain-ask/plain ./tasks/plain
valk dataset push plain-ask/savvy ./tasks/savvy
valk agent push ./agents/one_shot
# reference solution: should score 100%
valk run start --agent oracle --dataset plain-ask/plain --provider modal --follow
# a model (the key is a Valkyrie secret; the base URL is any OpenAI-compatible endpoint)
./scripts/hosted_run.sh plain-glm-5.4 zai-org/GLM-5.4 https://YOUR-ENDPOINT/v1
./scripts/hosted_run.sh savvy-glm-5.4 zai-org/GLM-5.4 https://YOUR-ENDPOINT/v1 plain-ask/savvy
```

`agents/one_shot` makes one chat-completions call with the task text and no system prompt, tools or retries on content, so the score reflects the model and not a harness.

Local checks, no sandbox needed (`npm i playwright` in `grader/` first):

```bash
python3 grader/selftest/run.py          # broken twins of the reference page, each must fail exactly one check
python3 scripts/regrade.py v3           # re-grade every saved page with the current grader
python3 scripts/build_explorer.py v3    # results/ and the explorer in docs/
python3 scripts/build_results.py v3     # the tables in this README
```

## Layout

```
briefs/businesses.json   the 24 businesses and their requests
scripts/rerun.sh         one command: re-grade every published page and rebuild the tables
scripts/build_tasks.py   builds the Harbor task folders
tasks/{plain,savvy}/      the benchmark (tasks/savvy2 and tasks/designer are the two control sets): task.toml, instruction.md, tests/, environment/Dockerfile, solution/solve.sh, metric.py
grader/                  grade.mjs, checks.json, test.sh, Dockerfile, selftest/, redteam/, audit/
agents/one_shot/         the single-call agent
oracle/index.html        the reference page
results/                 scores for every model and arm (score.json, rewards.jsonl), gaps.json, parity.json, tables.md
docs/                    results explorer: open docs/index.html. One worked example, the gap chart, the leaderboard,
                         thumbnails of every page, and every score with the page and the reasons behind it
WRITEUP.md               the short write-up
PROGRESS.md              the build log: every decision, false alarm and fix, in order
```

## Limits

- One page type (a small-business site) and one output format (a single HTML file). No multi-page apps or frameworks.
- Code checks measure whether a page is well built, not whether it is beautiful or right for the business. Range is a proxy for sameness, not for taste.
- The longer-text and long-word checks assume the owner will replace the placeholder wording, which is the normal fate of a generated page.
- Thresholds (95 characters a line, 24px targets, 11px text) follow the cited rules where they give a number and are stated in `checks.json` where they do not.
- A single file with no network cannot send a form anywhere, so the form checks test that the page validates and answers, not that a message arrives.
- Known holes left open, each with a page in `grader/redteam/`: a dark colour scheme is not graded (1 of 96 pages we looked at had one), headings faked with styled divs, text scaled down with a transform, lines that overlap, and pages built to sit exactly on a threshold.
- Part of the larger gap on weaker models is headroom: a model at 0.94 has less left to fix than a model at 0.77.
- The four Claude models are within 0.02 of each other on the plain ask. They separate by category and by gap, not by total.
- The Claude models were run through the Claude Code command line on a laptop, not through Valkyrie, because we had no API key for them. Their pages are scored by the same grader, but the harness differs from the one-shot agent the open models used, so compare the two groups with care.
- All published numbers come from re-grading the saved pages with one frozen copy of the grader (`scripts/regrade.py`), so every model and arm is scored by identical code. The scores Valkyrie showed during the day came from earlier versions of the grader. A fresh run on Valkyrie will score about 0.01 lower than the tables here, because the sandbox is slightly stricter on the layout stress checks (see Checks on the grader).

## Credits

Check rules draw on WCAG 2.2 (W3C) and on Emil Kowalski's design engineering skills (MIT, © 2026 Emil Kowalski). Built for the Frontier AI Evals hackathon at Cornell, Design track, on Vals AI's Valkyrie with Modal sandboxes.
