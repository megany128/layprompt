# LayPrompt: write-up

Frontier AI Evals hackathon at Cornell, Design track. Built solo in one day on Vals AI's Valkyrie with Modal sandboxes.

## The question

Most people who ask an AI for a website are not designers. They write two sentences, they cannot tell a focus ring from a tap target, and they will not find out that the phone menu never opens until a customer tells them. **LayPrompt measures how well built that website is (can a visitor read it, use it on a phone, use it with a keyboard, and get a response from every button, link and form), and what one sentence of asking would have bought. It does not measure how good the site looks.**

## What is new

- **The grader uses the page.** Accessibility linters read markup. LayPrompt opens each page in a real browser as a phone and as a desktop and operates it: it tabs through every control, opens the menu, clicks every button, submits the form empty and filled in, follows every navigation link, measures contrast from the pixels, shrinks the screen to 320px, widens the text spacing, lengthens the headings, switches JavaScript off and asks for reduced motion.
- **No model judges anything.** All 38 scored checks are code, and each is tied to a written rule (WCAG 2.2, Emil Kowalski's published design engineering rules, Apple and Material platform guidance). A check is scored only if a visitor could notice the failure and the sources agree; six contested or style-only rules are reported and not scored.
- **The request is the experiment.** Every business is asked for twice: the **plain** ask (the benchmark) and the **savvy** ask (the plain ask plus one sentence asking for accessibility and tested edge cases). The plain score is what an ordinary person gets. The paired gap between the two is the cost of not knowing to ask, which is the part that is specific to a non-expert.

## Tasks

24 small businesses chosen to pull in different directions, from a monster truck rally to a hospice (`briefs/businesses.json`). Each request is two or three sentences in the owner's voice and ends by asking for one way to get in touch, so every page has a form to test. The model returns one self-contained `index.html`. Tasks are in Harbor format, one folder per task, with a reference solution that scores 1.00.

## Why the grader can be trusted

1. **A deliberately plain reference page scores 1.00.** A perfect score needs care, not flair.
2. **Every check has a broken twin.** The self-test breaks the reference page one way at a time; each twin must fail exactly the check it targets and nothing else.
3. **It was attacked.** A red team wrote 62 pages to fool the first grader in both directions. The frozen grader closes 46 of them. The 16 left open (for example a dark colour scheme, or headings faked with styled divs) are listed in the repository.
4. **It was audited by hand** against 39 real model pages (30 kinds of missed defect and 11 false alarms in the first grader). The largest finding, that contrast was being judged on a median of 9.5% of a page's text, led to measuring contrast from pixels.
5. **No number was reported until failures behind it were read.** That habit found more false alarms after the audit, among them hidden skip links read as invisible text, spam-trap fields the grader was typing into, and a length gate that scored four real pages zero. Each one is in `PROGRESS.md` with its fix.
6. **It runs the same on Valkyrie.** The reference solution scores 100% on all 24 frozen tasks. For 48 pages graded both inside the Modal sandbox and on a laptop with the same `grade.mjs`, 1,530 of 1,554 individual check results are identical (mean score 0.913 against 0.922). The 24 that differ are layout stress checks, which we attribute to different installed fonts.

## Results

Ten models each built the 24 websites from the plain ask and again from the savvy ask: 480 pages.

- **The plain ask separates models.** Scores run from 0.77 (Qwen 3.8 Max, GLM 5.4) to 0.94 (Claude Opus 5.5, Claude Sonnet 5.5), with 95% intervals of about ±0.02 to ±0.04.
- **Nobody gets a clean page by default.** 1 of 240 plain pages passes every check. The average page has 2.2 defects from the best model and 7.4 from the worst.
- **One sentence helps every model.** The savvy ask raises all ten scores, by 0.01 to 0.13; for nine the 95% interval excludes zero. The gap is about 0.02 for the strongest models and 0.09 to 0.13 for the four weakest. A person who doesn't know to ask loses the most on the models that are already weakest.
- **Asking never closes the gap.** With the savvy sentence, 8 of 240 pages are clean and the models still ship 1.2 to 4.9 defects a page.
- **What asking fixes, and what it doesn't.** Pages with no contrast failures go from 34% to 72%, pages that survive one long word from 64% to 82%, pages still readable with JavaScript off from 73% to 90%. Feedback when a button is pressed does not move (28%, then 24%), nor do navigation links that land under a sticky header (87% both times). Asked to be careful, models get more defensive but not more responsive.
- **The pages also look more alike.** A separate fingerprint of each page's look (colour, type, shape, density) shows the pages a model builds for 24 unrelated businesses are more alike under the savvy ask for all ten models (mean range 0.75 to 0.62). This shows sameness, not whether a visitor would find the pages better or worse; that question is open.
- **It is the asking, not the length.** As a control, nine models were given long designer-written briefs with audience, tone and visual direction but no request for care. Mean craft was 0.85, the same as on the plain ask.

The full tables, with 95% bootstrap intervals over businesses, are in the README. Every number opens to its page and its reasons in the explorer (`docs/index.html`).

## Limits

- One page type and one output format: a single-file small-business site.
- The checks measure whether a page is well built, not whether it is beautiful or right for the business. Range is a measure of sameness, not of taste. Whether the savvy ask changes how good a page looks to a visitor is not measured; a blind pairwise comparison with a written rubric, checked against human picks, is the natural next step.
- The savvy ask is one sentence. A second wording with none of the same key words, run on three models, also raised all three (by 0.02, 0.04 and 0.12), but two wordings are not every way of asking.
- The four Claude models were run through the Claude Code command line on a laptop because we had no API key for them on Valkyrie; the six open models ran one-shot on Valkyrie. The pages are scored by the same grader, but the harness differs, so compare the two groups with care.
- Published numbers come from re-grading every saved page on a laptop with one frozen copy of the grader. A fresh run on Valkyrie scores about 0.01 lower, because the sandbox is slightly stricter on the layout stress checks.
- The four Claude models are within 0.02 of each other on the plain ask. They separate by category and by gap, not by total.
- Part of the larger gap on weaker models is headroom: a model at 0.94 has less left to fix than a model at 0.77.

## Rerun it

```bash
python3 scripts/build_tasks.py
valk dataset push plain-ask/plain ./tasks/plain
valk dataset push plain-ask/savvy ./tasks/savvy
./scripts/hosted_run.sh plain-glm-5.4 zai-org/GLM-5.4 https://YOUR-ENDPOINT/v1
```

The README has the full steps, including the self-test and re-grading saved pages locally.
