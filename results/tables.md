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
