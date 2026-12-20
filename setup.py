#!/usr/bin/env python3
"""Run once: python setup.py   -> fills in your details everywhere."""
import glob, html, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
ask = [("USERNAME","GitHub username (required)"),("NAME","Your display name"),
 ("ROLE","Role / headline (e.g. Student, Developer)"),("LOCATION","Location"),
 ("WORKING_ON","Currently working on"),("LEARNING","Currently learning"),
 ("ASK_ME","Ask me about"),("EMAIL","Email"),("LINKEDIN","Your LinkedIn URL")]
vals = {}
for k,q in ask:
    v = input(q + ": ").strip()
    while k == "USERNAME" and not v: v = input("Username is required: ").strip()
    vals[k] = v or "-"
for f in ["README.md"] + glob.glob("assets/*.svg"):
    s = open(f, encoding="utf-8").read()
    for k,v in vals.items():
        s = s.replace("{{"+k+"}}", html.escape(v) if f.endswith(".svg") else v)
    open(f, "w", encoding="utf-8").write(s)
print("Done. Commit and push, then run the Generate Snake action once.")
