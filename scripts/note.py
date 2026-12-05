#!/usr/bin/env python3
"""Small helper for the progress page: note.py log "<time>" "<title>" "<body>" ["<decision>"]  |  note.py set <key> '<json>'"""
import json, sys, pathlib
p = pathlib.Path(__file__).resolve().parent.parent / "report/content.json"; c = json.loads(p.read_text())
if sys.argv[1] == "log":
    e = {"time": sys.argv[2], "title": sys.argv[3], "body": sys.argv[4]}
    if len(sys.argv) > 5: e["decision"] = sys.argv[5]
    c["log"].insert(0, e)
else: c[sys.argv[2]] = json.loads(sys.argv[3])
p.write_text(json.dumps(c, indent=1, ensure_ascii=False))
