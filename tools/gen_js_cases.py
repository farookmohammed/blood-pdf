#!/usr/bin/env python3
"""Writes bloodpdf/src/js/cases_tests.blood: scripts from js_cases/ and what Node.js prints for them.

usage: gen_js_cases.py     (needs Node.js 22 or later; the local time is taken to be UTC)"""
import os, pathlib, subprocess

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "bloodpdf/src/js/cases_tests.blood"
RUN = """
const out = [];
globalThis.print = (...a) => out.push(a.map(String).join(" "));
process.on("exit", () => process.stdout.write(out.join("\\n")));
(0, eval)(require("fs").readFileSync(0, "utf8"));
"""


def node(code):
    r = subprocess.run(["node", "-e", RUN], input=code, capture_output=True, text=True, env={**os.environ, "TZ": "UTC"})
    if r.returncode:
        raise SystemExit(f"{code[:200]}\n{r.stderr}")
    return r.stdout


def lit(s):
    named = {'"': '\\"', "\\": "\\\\", "$": "$$", "\n": "\\n", "\t": "\\t", "\r": "\\r"}
    return '"' + "".join(named.get(c) or (c if " " <= c < "\x7f" or c > "\xa0" and c.isprintable() else f"\\u{{{ord(c):x}}}") for c in s) + '"'


cases = [(f"print({l})", node(f"print({l})")) for l in (HERE / "js_cases/lines.txt").read_text().splitlines() if l]
for p in sorted((HERE / "js_cases").glob("*.js")):
    # A blank line ends a case, so that one that fails is easy to find.
    for part in p.read_text().split("\n\n"):
        if part.strip():
            cases.append((part.strip(), node(part)))
with OUT.open("w") as f:
    f.write("// Written by tools/gen_js_cases.py: scripts, and what Node.js prints for them.\nnamespace bloodpdf.js\n\n")
    f.write(f"const JS_CASES: [str; {2 * len(cases)}] = [\n")
    for a, b in cases:
        f.write(f"    {lit(a)}, {lit(b)},\n")
    f.write("]\n")
print(len(cases), "cases")
