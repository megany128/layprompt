### Plain ask: the benchmark

Craft is the mean score over 24 pages (1.00 = the page fails nothing). The interval is a 95% bootstrap interval over businesses. Defects is the mean number of checks a page fails.

| Model | Craft | 95% interval | Defects per page | Clean pages | Legible | Touch | Keyboard | Integrity | Function | Resilience |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Claude Opus 5.5 † | **0.94** | 0.93 to 0.95 | 2.2 | 1 of 24 | 0.93 | 0.96 | 0.99 | 0.99 | 0.86 | 0.92 |
| Claude Sonnet 5.5 † | **0.94** | 0.93 to 0.95 | 2.4 | 0 of 24 | 0.99 | 0.98 | 1.00 | 1.00 | 0.75 | 0.90 |
| Claude Haiku 5.5 † | **0.92** | 0.91 to 0.94 | 2.7 | 0 of 24 | 0.84 | 0.96 | 1.00 | 0.97 | 0.85 | 0.92 |
| Claude Fable 5.2 † | **0.92** | 0.90 to 0.94 | 2.9 | 0 of 24 | 0.88 | 0.94 | 1.00 | 1.00 | 0.86 | 0.85 |
| DeepSeek V4.1 Flash | **0.89** | 0.87 to 0.91 | 3.3 | 0 of 24 | 0.77 | 0.94 | 0.98 | 0.85 | 0.93 | 0.88 |
| Inkling | **0.86** | 0.84 to 0.88 | 4.7 | 0 of 24 | 0.83 | 0.92 | 0.99 | 0.91 | 0.82 | 0.67 |
| Kimi K3 | **0.80** | 0.78 to 0.83 | 6.4 | 0 of 24 | 0.64 | 0.86 | 0.91 | 0.94 | 0.83 | 0.66 |
| Muse Spark Open | **0.79** | 0.75 to 0.83 | 6.9 | 0 of 24 | 0.69 | 0.77 | 0.93 | 0.92 | 0.72 | 0.72 |
| GLM 5.4 | **0.77** | 0.74 to 0.81 | 7.4 | 0 of 24 | 0.58 | 0.81 | 0.85 | 0.93 | 0.80 | 0.67 |
| Qwen 3.8 Max | **0.77** | 0.74 to 0.79 | 7.4 | 0 of 24 | 0.51 | 0.76 | 0.87 | 0.97 | 0.78 | 0.71 |

† Run with the Claude Code command line on a laptop (no API key for Valkyrie); same tasks, same grader. All other models ran on Valkyrie with Modal.

### What knowing to ask buys: plain against savvy

The savvy ask adds one sentence asking for accessibility, phones and tested edge cases. The gap is paired by business; an interval that excludes zero is marked.

| Model | Plain | Savvy | Gap | 95% interval | Defects per page, plain to savvy |
| --- | --- | --- | --- | --- | --- |
| Claude Opus 5.5 | 0.94 | 0.96 | +0.02 * | +0.01 to +0.04 | 2.2 to 1.5 |
| Claude Sonnet 5.5 | 0.94 | 0.95 | +0.01 * | +0.00 to +0.02 | 2.4 to 2.1 |
| Claude Haiku 5.5 | 0.92 | 0.96 | +0.03 * | +0.02 to +0.05 | 2.7 to 1.5 |
| Claude Fable 5.2 | 0.92 | 0.97 | +0.04 * | +0.03 to +0.06 | 2.9 to 1.2 |
| DeepSeek V4.1 Flash | 0.89 | 0.96 | +0.06 * | +0.04 to +0.09 | 3.3 to 1.6 |
| Inkling | 0.86 | 0.90 | +0.04 | -0.00 to +0.07 | 4.7 to 3.7 |
| Kimi K3 | 0.80 | 0.93 | +0.13 * | +0.10 to +0.16 | 6.4 to 2.5 |
| Muse Spark Open | 0.79 | 0.90 | +0.11 * | +0.07 to +0.15 | 6.9 to 3.5 |
| GLM 5.4 | 0.77 | 0.89 | +0.11 * | +0.08 to +0.15 | 7.4 to 4.1 |
| Qwen 3.8 Max | 0.77 | 0.85 | +0.09 * | +0.05 to +0.13 | 7.4 to 4.9 |

### What taste words buy: plain against a designer brief

Range is how different a model's pages for unrelated businesses are from one another (0 = one template, 1 = as varied as designer-briefed pages). Pale pages are light, low-colour pages.

| Model | Craft, plain | Craft, designer | Range, plain | Range, designer | Pale pages, plain | Pale pages, designer |
| --- | --- | --- | --- | --- | --- | --- |
| Claude Opus 5.5 | 0.94 | 0.88 | 0.79 | 0.79 | 54% | 50% |
| Claude Sonnet 5.5 | 0.94 | 0.95 | 0.68 | 0.94 | 54% | 48% |
| Claude Haiku 5.5 | 0.92 | 0.90 | 0.66 | 0.87 | 54% | 50% |
| Claude Fable 5.2 | 0.92 | 0.97 | 0.82 | nan | 38% | 0% |
| DeepSeek V4.1 Flash | 0.89 | 0.89 | 0.65 | 0.85 | 54% | 50% |
| Inkling | 0.86 | 0.75 | 0.76 | nan | 29% | 0% |
| Muse Spark Open | 0.79 | 0.67 | 0.76 | nan | 58% | 0% |
