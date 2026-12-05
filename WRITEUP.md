# LayPrompt

> "AI lowers the floor, but raises the ceiling."
> Dylan Field, CEO of Figma ([as reported by Greylock](https://greylock.com/?p=12179))

The floor is where most people are standing. Lovable says 80% of the people building on it are in non-technical roles. Figma says about two thirds of its monthly users aren't designers, and that nearly 60% of the files made in Figma Make in 2025 came from non-designers.

These are people who type two sentences, get a website back, and have no way to tell whether it's any good. They don't know what a focus ring is. They won't find out the phone menu never opens until a customer tells them.

Everyone talks about the ceiling. I wanted to know what's waiting for people at the floor.

## What we measure

How well built a website is when the person asking doesn't know what to ask for.

Not how it looks. Whether it works: can a visitor read it, use it on a phone, use it with a keyboard, and get a response from every button, link and form? Does it survive a small screen, longer text, or JavaScript switched off?

Then the part that makes it a story. Every request is run twice. Once exactly as a business owner would type it. And once with a single extra sentence, the kind a designer would think to add: *"please make sure it's accessible and works well on phones, and test all the edge cases so that nothing on it is broken."*

The first score is what a layperson gets. The difference between the two is what it costs them to not know that sentence.

## Why existing evals miss it

They test the ceiling. The prompts are written by people who already know what good looks like, so they tell you what a model can do when it's asked well. Almost nobody is asked well.

Three more gaps:

- **Accessibility checkers read the code.** They don't open the menu or submit the form, so a page can pass and still be broken in your hand.
- **Screenshot-and-judge benchmarks ask a model to rate a picture.** A picture can't tell you whether the button does anything, and you can't rerun a model's opinion and get the same answer.
- **One prompt per task.** If you only ask one way, you can't separate what a model does by default from what it could have done if you'd known to ask.

LayPrompt changes the person asking, and then actually uses what comes back.

## Tasks

24 small businesses, picked to pull in different directions: a monster truck rally, a hospice, a punk label, a private bank, a tea room with eight seats.

Each request is two or three sentences in the owner's own voice, with no design words in it, and ends by asking for some way to get in touch. So every page has a form to test. The tea room owner, for example, says they have eight seats, take reservations only, run a 90-minute tea ceremony, and want guests to be able to request a reservation on the site. That's the whole brief.

The model gives back one self-contained page. Tasks are standard Harbor folders that run on Valkyrie with Modal sandboxes, and the reference solution scores 100%.

## Grader

All code. No model judges anything.

It opens each page in a real browser, as a phone and as a desktop, and uses it the way a design engineer would in a review. It tabs through every control. It opens the phone menu. It clicks every button. It submits the form empty, then filled in. It follows every link in the navigation. It measures text contrast from the actual pixels. Then it makes life hard: a 320px screen, wider text spacing, longer headings, JavaScript off, reduced motion.

That's 38 checks, each tied to a written rule (WCAG 2.2, Emil Kowalski's design engineering rules, Apple and Material guidance). A check only counts if a visitor could notice the failure and the sources agree it's a failure.

Why trust a grader built in a day?

- **Every check has a broken twin.** A copy of the reference page, broken in one way, has to fail that check and nothing else. All 54 do.
- **I had it attacked.** A red team wrote 62 pages to fool it. It now catches 46, and the 16 it misses are listed in the repo.
- **I checked it by hand.** 39 real pages, one at a time. That's how I found the first version was only judging contrast on about a tenth of the text.
- **I read the failures before reporting any number.** That caught more false alarms, like the grader typing into a hidden spam trap and blaming the page.
- **It behaves the same on Valkyrie.** On 48 pages graded in the sandbox and on my laptop, 1,530 of 1,554 check results match.

## Results

Ten models, 24 businesses, two ways of asking: 480 pages.

**If you just ask, you get a flawed website.** Scores run from 0.77 to 0.94. Out of 240 pages, exactly one came back with nothing wrong. The best model averages 2.2 defects a page. The worst averages 7.4.

**One sentence helps every single model.** All ten improve, and for nine of them it's beyond chance.

**The weaker the model, the more it costs you to not know.** For the strongest models the gap is about 0.02. For the four weakest it's 0.09 to 0.13. So the people who know the least, on the cheapest tools, lose the most.

| Model | Just asking | With the sentence | Gap |
| --- | --- | --- | --- |
| Claude Opus 5.5 | 0.94 | 0.96 | +0.02 |
| Claude Sonnet 5.5 | 0.94 | 0.95 | +0.01 |
| Claude Haiku 5.5 | 0.92 | 0.96 | +0.03 |
| Claude Fable 5.2 | 0.92 | 0.97 | +0.04 |
| DeepSeek V4.1 Flash | 0.89 | 0.96 | +0.06 |
| Inkling | 0.86 | 0.90 | +0.04 |
| Kimi K3 | 0.80 | 0.93 | +0.13 |
| Muse Spark Open | 0.79 | 0.90 | +0.11 |
| GLM 5.4 | 0.77 | 0.89 | +0.12 |
| Qwen 3.8 Max | 0.77 | 0.86 | +0.09 |

**Asking never gets you all the way.** Even with the sentence, only 8 of 240 pages are clean, and models still ship 1.2 to 4.9 defects a page.

**What asking fixes, and what it doesn't.** Pages with no contrast problems go from 34% to 72%. Pages that still work with JavaScript off go from 73% to 90%. But a button that reacts when you press it? 28% before, 24% after. Asked to be careful, models get more defensive. They don't get more responsive.

**It's the asking, not the length.** I gave nine models long, detailed briefs written the way a designer would, but without asking for care. They scored the same as the plain request. And a second version of the sentence, with none of the same key words, still helped all three models I tried it on.

**One side effect.** With the careful sentence, the 24 sites a model builds start to look more alike, for all ten models. Whether people like them more or less, I don't know yet.

## What to keep in mind

- The four Claude models ran through the Claude Code command line because I had no API key for them on Valkyrie. The six open models ran one-shot on Valkyrie. Same grader, different harness, so compare those two groups with care.
- The four Claude models sit within 0.02 of each other when you just ask. They separate by the size of the gap, not the total.
- Part of the bigger gap on weaker models is headroom: a model at 0.94 has less left to fix than one at 0.77.
- It's one kind of page, a single-file small-business site, and it measures how well built the page is, not whether it's beautiful.
- A fresh run on Valkyrie scores about 0.01 lower than the published numbers, because the sandbox is slightly stricter on the layout stress checks.

Every number opens to the page behind it: [megany128.github.io/layprompt](https://megany128.github.io/layprompt/). The full tables with intervals and the one command to rerun everything (`./scripts/rerun.sh`) are in the README.

## Sources for the opening

All three figures are reported by the companies themselves.

- Dylan Field quote: [Greylock](https://greylock.com/?p=12179)
- Lovable, 80% of builders in non-technical roles: [Lovable, "A first look at the build economy"](https://lovable.dev/blog/a-first-look-at-the-build-economy)
- Figma, about two thirds of monthly active users are not designers: [Figma newsroom](https://www.figma.com/newsroom/)
- Figma Make, nearly 60% of 2025 files created by non-designers: [diginomica](https://diginomica.com/figma-crosses-1-billion-revenue-its-whos-doing-designing-matters)
