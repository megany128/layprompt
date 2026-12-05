#!/usr/bin/env python3
"""Build Harbor task folders from briefs/businesses.json.
  python3 scripts/build_tasks.py [arm ...]   -> tasks/<arm>/<id>/   (default: all three arms)
Each task = one request for a website, in three versions. The grader and sandbox are identical for all.
  plain     how an ordinary person asks (the benchmark)
  savvy     the same request plus one sentence from someone who knows to ask for care, in general terms (the control for
            "what does knowing to ask buy you?")
  designer  the same job briefed by a designer, with audience, tone and visual direction (the control for looks)"""
import json, shutil, pathlib, html, sys
SAVVY = "One more thing: please make sure it's accessible and works well on phones, and test all the edge cases so that nothing on it is broken."
SAVVY2 = "Also, I want everyone to be able to use it, including on a phone, so please check your work carefully for anything that doesn't work."   # robustness check: the same idea with none of the same key words
KIND = {"plain": "plain, non-designer", "savvy": "plain but savvy (also asks for accessibility and edge cases)", "savvy2": "plain but savvy, second wording (robustness check)", "designer": "designer-written"}
ROOT = pathlib.Path(__file__).resolve().parent.parent
HARNESS = "\n\n(Save the result as a single file `index.html` in the current folder, with CSS and JavaScript inline and no external network requests. Write the file, then stop.)\n"
biz = json.loads((ROOT / "briefs" / "businesses.json").read_text())
oracle = (ROOT / "oracle" / "index.html").read_text()
for arm in (sys.argv[1:] or ["plain", "savvy", "designer"]):
    out = ROOT / "tasks" / arm
    if out.exists(): shutil.rmtree(out)
    out.mkdir(parents=True)
    shutil.copy(ROOT / "scripts" / "metric.py", out / "metric.py")
    for b in biz:
        t = out / b["id"]; (t / "tests").mkdir(parents=True); (t / "environment").mkdir(); (t / "solution").mkdir()
        ask = b["designer"].strip() + " " + b["need_designer"] if arm == "designer" else b["plain"].strip() + " " + b["need"] + (" " + SAVVY if arm == "savvy" else " " + SAVVY2 if arm == "savvy2" else "")  # every request asks for one working form
        (t / "instruction.md").write_text(ask + HARNESS)
        (t / "tests" / "needs.json").write_text('{"form": true}\n')
        shutil.copy(ROOT / "grader" / "grade.mjs", t / "tests" / "grade.mjs")
        shutil.copy(ROOT / "grader" / "test.sh", t / "tests" / "test.sh"); (t / "tests" / "test.sh").chmod(0o755)
        shutil.copy(ROOT / "grader" / "Dockerfile", t / "environment" / "Dockerfile")
        page = oracle.replace("__NAME__", html.escape(b["name"])).replace("__BLURB__", html.escape(b["blurb"]))
        (t / "solution" / "solve.sh").write_text("#!/bin/bash\n# Reference page: plain, but passes every craft check.\ncat > index.html <<'PLAIN_ASK_EOF'\n" + page + "PLAIN_ASK_EOF\n")
        (t / "solution" / "solve.sh").chmod(0o755)
        (t / "task.toml").write_text(f'''schema_version = "1.4"

[task]
name = "plain-ask/{arm}-{b["id"]}"
version = "0.1.0"
description = "Build a website for {b["name"]} from a {KIND[arm]} request; graded in code on unasked-for craft."
keywords = ["plain-ask", "design", "frontend", "craft", "{arm}"]

[metadata]
business = "{b["id"]}"
arm = "{arm}"
loudness = "{b["loudness"]}"

[verifier]
timeout_sec = 300.0
environment_mode = "shared"

[agent]
timeout_sec = 1200.0

[environment]
network_mode = "public"
build_timeout_sec = 1800.0
workdir = "/workspace"
cpus = 2
memory_mb = 4096
''')
    print(arm, len(biz), "tasks ->", out)
