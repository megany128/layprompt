#!/usr/bin/env python3
"""one_shot agent: send the task's request to a chat-completions endpoint once and save the page it returns.
The key is read from OPENAI_API_KEY (pass it with `-s OPENAI_API_KEY <secret>`). Standard library only."""
import argparse, json, os, re, sys, time, urllib.request, urllib.error, pathlib

ap = argparse.ArgumentParser()
ap.add_argument("statement"); ap.add_argument("--model", required=True); ap.add_argument("--base-url", required=True)
ap.add_argument("--max-tokens", default="64000"); ap.add_argument("--out", default="index.html")
a = ap.parse_args()
logs = pathlib.Path(os.environ.get("ONE_SHOT_LOGS", "/logs/one_shot")); logs.mkdir(parents=True, exist_ok=True)
prompt = pathlib.Path(a.statement).read_text() + "\n\nYou have no tools here. Reply with the complete contents of index.html in one ```html code block and nothing else."
body = json.dumps({"model": a.model, "messages": [{"role": "user", "content": prompt}], "max_tokens": int(a.max_tokens)}).encode()
url = a.base_url.rstrip("/") + "/chat/completions"
err, data = None, None
for attempt in range(6):
    try:
        req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json", "Authorization": "Bearer " + os.environ.get("OPENAI_API_KEY", "")})
        with urllib.request.urlopen(req, timeout=900) as r:
            data = json.loads(r.read()); break
    except urllib.error.HTTPError as e:
        err = f"HTTP {e.code}: {e.read()[:300]!r}"
        if e.code not in (408, 409, 429, 500, 502, 503, 504, 529): break
    except Exception as e:  # timeouts, resets
        err = repr(e)[:300]
    time.sleep(min(60, 5 * 2 ** attempt))
summary = {"agent": "one_shot", "model": a.model, "attempts": attempt + 1, "outcome": "error", "error": err}
if data:
    msg = (data.get("choices") or [{}])[0].get("message", {}) or {}
    text = msg.get("content") or ""
    if isinstance(text, list): text = "".join(p.get("text", "") for p in text if isinstance(p, dict))
    (logs / "response.md").write_text(text)
    m = re.search(r"```(?:html)?\s*\n(.*?)```", text, re.S | re.I) or re.search(r"(<!doctype html.*</html>)", text, re.S | re.I)
    page = m.group(1) if m else (text if "<html" in text.lower() else "")
    if not m and "```" in text and "<html" in text.lower():  # code block cut off by the token cap
        page = text.split("```", 1)[1].split("\n", 1)[-1]
    summary.update(outcome="ok" if page else "no_html", error=None if page else "no html in reply", usage=data.get("usage"), finish_reason=(data.get("choices") or [{}])[0].get("finish_reason"), truncated=(data.get("choices") or [{}])[0].get("finish_reason") == "length")
    if page: pathlib.Path(a.out).write_text(page)
(logs / "summary.json").write_text(json.dumps(summary, indent=1))
print(json.dumps({k: summary[k] for k in ("outcome", "attempts", "error")}))
if summary["outcome"] != "ok" and os.environ.get("VALKYRIE_ERROR_PATH"):
    pathlib.Path(os.environ["VALKYRIE_ERROR_PATH"]).write_text(f"AgentError: {summary['outcome']} {str(summary['error'])[:200]}\n")
sys.exit(0)
