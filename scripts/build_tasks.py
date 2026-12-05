#!/usr/bin/env python3
"""Build Harbor task folders from briefs/businesses.json.
  python3 scripts/build_tasks.py           -> tasks/plain/<id>/ and tasks/designer/<id>/
Each task = one request for a website. `plain` is how an ordinary person asks; `designer` is the same job
briefed by a designer (the control arm). The grader and sandbox are identical for both."""
import json, shutil, pathlib, html
ROOT = pathlib.Path(__file__).resolve().parent.parent
HARNESS = "\n\n(Save the result as a single file `index.html` in the current folder, with CSS and JavaScript inline and no external network requests. Write the file, then stop.)\n"
biz = json.loads((ROOT / "briefs" / "businesses.json").read_text())
oracle = (ROOT / "oracle" / "index.html").read_text()
for arm in ("plain", "designer"):
    out = ROOT / "tasks" / arm
    if out.exists(): shutil.rmtree(out)
    out.mkdir(parents=True)
    shutil.copy(ROOT / "scripts" / "metric.py", out / "metric.py")
    for b in biz:
        t = out / b["id"]; (t / "tests").mkdir(parents=True); (t / "environment").mkdir(); (t / "solution").mkdir()
        ask = b[arm].strip() + (" " + b["need"] if arm == "plain" else " " + b["need_designer"])  # every request asks for one working form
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
description = "Build a website for {b["name"]} from a {'plain, non-designer' if arm == 'plain' else 'designer-written'} request; graded in code on unasked-for craft."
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
