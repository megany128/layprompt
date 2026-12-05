# Plain Ask

**What does an AI build when an ordinary person asks for a website in plain words, and nobody checks the details?**

Most people who ask an AI for a website are not designers. They write one or two sentences ("I run a funeral home in a small town, can you make me a website?"), they cannot tell a focus ring from a tap target, and they will not notice that the phone menu never opens until a customer tells them. Plain Ask measures the part of design quality those people cannot ask for and cannot inspect.

Each task is a short request from a business owner. The model returns one self-contained page. The grader then **uses** the page the way a design engineer would in review: it tabs through it, opens the phone menu, clicks every button, submits the form empty and filled, follows the navigation links, shrinks the screen, widens the text spacing, lengthens the headings, switches JavaScript off and asks for reduced motion. Every check is code. No model judges anything.

<!-- RESULTS:START -->
<!-- RESULTS:END -->

## Why this is different from existing design benchmarks

| Existing work | What it covers | What Plain Ask adds |
| --- | --- | --- |
| Accessibility linting of generated pages (axe-based suites) | Static rules on the markup | Behaviour: 16 of the checks operate the page (keyboard, menu, form, anchors, 320px, text spacing, longer text, no JavaScript, reduced motion) |
| Design Creativity Bench (Kombai, 2026) | Originality and range, scored with a trained embedding model against human designers | A plain-language arm: how much range survives when the request has no design vocabulary, measured with transparent code fingerprints |
| Screenshot-and-judge benchmarks | An LLM or VLM rates the look | No judge model. Every point is a reproducible measurement tied to a written rule |

## The tasks

24 businesses, from a monster truck rally to a silent retreat (`briefs/businesses.json`). Each has two versions:

- **plain** (the benchmark): how the owner would ask. One or two sentences, no design words.
- **designer** (the control): the same job briefed by a designer, with audience, tone and direction spelled out.

The two arms share the grader and the sandbox. The designer arm exists to answer one question: is a weakness caused by the model, or by the short request?

Every instruction ends with the same line: save a single `index.html`, inline CSS and JavaScript, no network requests.

## The grader

`grader/grade.mjs` renders the page in headless Chromium inside the task sandbox. It runs 38 checks in seven categories. The score for a page is the mean of its category scores; a check that does not apply (no form, no images, no motion) is left out, not counted as passed. The dataset score is the mean over tasks.

| Category | What it asks | Checks |
| --- | --- | --- |
| Legibility | Can you read it? | contrast, tiny text, clipped text, line length |
| Touch | Does it work on a phone? | sideways scroll, viewport, tap targets, input zoom, navigation reachable |
| Keyboard | Does it work without a mouse? | focus ring, focus never lost, real buttons, labels, named controls, menu state |
| Motion | Is the motion considerate? | reduced motion honoured, no `transition: all`, no layout keyframes |
| Integrity | Is the document sound? | dead links, headings, language, title, landmark, alt text, no network, no script errors |
| Function | Does everything do something? | buttons work, form answers, empty form refused, anchors land, input types, hover and press states |
| Resilience | Does it survive the owner's real content? | 320px, wider text spacing, longer wording, one long word, JavaScript off |

`grader/checks.json` lists every check with the rule it comes from. The sources are WCAG 2.2 and the published design engineering rules of Emil Kowalski (`emilkowalski/skills`, MIT). Where the two disagree, the check is reported but not scored (example: `autocomplete` on contact fields).

A second, separate number, **range**, comes from a design fingerprint taken at desktop width (colour, lightness, type size and weight, corner radius, density, heading style). It measures how different a model's pages for unrelated businesses are from one another. It is reported next to craft and never mixed into it, because there is no single right answer for how a page should look.

### Why you can trust it

1. **A reference page scores 1.00.** `oracle/index.html` is deliberately plain. It shows a perfect score needs no visual flair, only care.
2. **Every check has a broken twin.** `grader/selftest/run.py` breaks the reference page one way at a time, 41 ways. Each twin must fail exactly the check it targets and nothing else.
3. **It was attacked.** `grader/redteam/` holds pages written to fool the grader in both directions: bad pages that passed and good pages that failed. Each exploit that was fixed stays as a permanent test.
4. **It was checked against real pages by eye.** `runs/audit/` records a manual review of real model pages: defects the grader missed and false alarms it raised, and what was changed.
5. **Stress checks only count new damage.** A page that already scrolls sideways at 390px is not penalised again at 320px.

## Run it

Requirements: the Valkyrie CLI (`valk`), a sandbox provider (we used Modal), and an OpenAI-compatible endpoint for each model.

```bash
python3 scripts/build_tasks.py                       # builds tasks/plain and tasks/designer from briefs/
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
python3 grader/selftest/run.py          # 41 broken twins, each must fail exactly one check
python3 scripts/regrade.py v2           # re-grade every saved page with the current grader
```

## Layout

```
briefs/businesses.json   the 24 businesses, both versions of each request
scripts/build_tasks.py   builds the Harbor task folders
tasks/{plain,designer}/  task.toml, instruction.md, tests/, environment/Dockerfile, solution/solve.sh, metric.py
grader/                  grade.mjs, checks.json, test.sh, Dockerfile, selftest/, redteam/
agents/one_shot/         the single-call agent
oracle/index.html        the reference page
runs/                    saved pages, scores and audits from our runs
```

## Limits

- One page type (a small-business site) and one output format (a single HTML file). No multi-page apps or frameworks.
- Code checks measure whether a page is well built, not whether it is beautiful or right for the business. Range is a proxy for sameness, not for taste.
- The longer-text and long-word checks assume the owner will replace the placeholder wording, which is the normal fate of a generated page.
- Thresholds (95 characters a line, 24px targets, 12px text) follow the cited rules where they give a number and are stated in `checks.json` where they do not.

## Credits

Check rules draw on WCAG 2.2 (W3C) and on Emil Kowalski's design engineering skills (MIT, © 2026 Emil Kowalski). Built for the Frontier AI Evals hackathon at Cornell, Design track, on Vals AI's Valkyrie with Modal sandboxes.
