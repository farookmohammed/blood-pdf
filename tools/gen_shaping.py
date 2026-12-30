#!/usr/bin/env python3
"""Generates src/data/unicode.blood, the character data for shaping, ordering and wrapping text.
Not needed to build or use the library.

usage: gen_shaping.py DUMP HARFBUZZ_CHECKOUT PPUCD OUT_DIR
DUMP is the output of dump_shaping.cc; PPUCD is icu4c/source/data/unidata/ppucd.txt of ICU.
"""
import sys, re, zlib, base64, os
dump, hb, ppucd, out = sys.argv[1:5]
def b64(b): return base64.b64encode(zlib.compress(b, 9)).decode()
def vi(n):
    o = bytearray()
    while n > 127: o.append(n & 127 | 128); n >>= 7
    o.append(n); return bytes(o)

BC = "L R AL EN ES ET AN CS NSM BN B S WS ON LRE LRO RLE RLO PDF LRI RLI FSI PDI".split()
LB = "XX BK CR LF CM NL SG WJ ZW GL SP ZWJ B2 BA BB HY CB CL CP EX IN NS OP QU IS NU PO PR SY AI AL CJ EB EM H2 H3 HL ID JL JV JT RI SA AK AP AS VF VI HH".split()

# Bidi and line-break classes, and brackets
top = 0x110000
bc = ["L"] * top; lb = ["XX"] * top; ea = ["N"] * top; mirror = {}; pair = {}
defaults, block = {}, {}
for l in open(ppucd, encoding="utf-8"):
    f = l.rstrip("\n").split(";")
    if f[0] not in ("defaults", "block", "cp", "unassigned"): continue
    a, _, b = f[1].partition(".."); a = int(a, 16); b = int(b, 16) if b else a
    p = dict(x.split("=", 1) for x in f[2:] if "=" in x)
    if f[0] == "defaults": defaults = p; continue
    if f[0] == "block": block = {**defaults, **p}; p = {}
    q = {**block, **p}
    for c in range(a, b + 1): bc[c] = q["bc"]; lb[c] = q["lb"]; ea[c] = q["ea"]
    if "bmg" in p: mirror[a] = int(p["bmg"], 16)
    if p.get("bpt") == "o": pair[a] = int(p["bpb"], 16)

scripts, tuples, runs, dec, arab, lig = [], [], [], [], [], []
index = {}; last = None
for l in open(dump):
    f = l.split()
    if f[0] == "P":
        c = int(f[1], 16)
        if f[4] not in scripts: scripts.append(f[4])
        if lb[c] not in LB: LB.append(lb[c]); print("new line-break class", lb[c])
        flags = int(f[9]) | int(f[10]) << 1 | (ea[c] in "FWH" or ea[c] in ("Fullwidth", "Wide", "Halfwidth")) << 2 | (ea[c] == "Na") << 3
        t = bytes([int(f[2]), int(f[3]), scripts.index(f[4]), BC.index(bc[c]), int(f[5]), int(f[6]), int(f[7]), int(f[8]), flags, LB.index(lb[c])])
        if t not in index: index[t] = len(tuples); tuples.append(t)
        if t == last: runs[-1][1] += 1
        else: runs.append([index[t], 1]); last = t
    elif f[0] == "D": dec.append((int(f[1], 16), int(f[2], 16), int(f[3], 16), int(f[4])))
    elif f[0] == "A": arab.append(" ".join(f[1:]))
    elif f[0] == "L": lig.append(" ".join(f[1:]))
print(len(scripts), "scripts", len(tuples), "kinds", len(runs), "runs", len(dec), "decompositions")
assert len(tuples) < 65536 and len(scripts) < 256
body = vi(len(tuples)) + b"".join(tuples) + b"".join(vi(n) + vi(t) for t, n in runs)
d = vi(len(dec)); prev = 0
for c, a, b, comp in dec: d += vi(c - prev) + vi(a) + vi(b << 1 | comp); prev = c
bad = []
for l in open(os.path.join(hb, "src/ms-use/IndicShapingInvalidCluster.txt"), encoding="utf-8"):
    s = l.split("#")[0].split(";")[0].split()
    if s: bad.append(" ".join(s))
# Syllable grammars: HarfBuzz's Ragel files, compiled to tables. A table has one row per state:
# first what a syllable ending here is (0 none, else kind + 1), then the next state per category.
def machine(name, kinds):
    t = open(os.path.join(hb, f"src/hb-ot-shaper-{name}-machine.rl"), encoding="utf-8").read()
    t = max(re.findall(r"%%\{(.*?)\}%%", t, re.S), key=len)
    t = re.sub(r"#.*", "", t)
    cats = {n: int(v) for n, v in re.findall(r"export\s+(\w+)\s*=\s*(\d+)\s*;", t)}
    head, main = t.split("main := |*")
    defs = dict(re.findall(r"^\s*(\w+)\s*=\s*([^;]+);", re.sub(r"export[^;]*;", "", head), re.M))
    trans, eps = [], []
    def state(): trans.append({}); eps.append(set()); return len(eps) - 1
    def parse(src):
        toks = re.findall(r"\w+|[()|*+?.]", src); pos = 0
        def alt():
            nonlocal pos
            a, b = seq()
            while pos < len(toks) and toks[pos] == "|":
                pos += 1; c, d = seq(); eps[a].add(c); eps[d].add(b)
            return a, b
        def seq():
            nonlocal pos
            a = b = state()
            while pos < len(toks) and toks[pos] not in "|)":
                if toks[pos] == ".": pos += 1; continue
                c, d = atom(); eps[b].add(c); b = d
            # A fresh start and end keep loops from leaking out.
            s, e = state(), state(); eps[s].add(a); eps[b].add(e); return s, e
        def atom():
            nonlocal pos
            x = toks[pos]; pos += 1
            if x == "(": a, b = alt(); assert toks[pos] == ")"; pos += 1
            elif x in cats or x == "any":
                a, b = state(), state()
                for v in (range(64) if x == "any" else [cats[x]]): trans[a].setdefault(v, set()).add(b)
            else: a, b = parse(defs[x])
            while pos < len(toks) and toks[pos] in "*+?":
                op = toks[pos]; pos += 1
                s, e = state(), state(); eps[s].add(a); eps[b].add(e)
                if op != "+": eps[s].add(e)
                if op != "?": eps[b].add(a)
                a, b = s, e
            return a, b
        r = alt(); assert pos == len(toks), src; return r
    start, accept = state(), {}
    rules = re.findall(r"([^;{}]+?)=>\s*\{\s*(\w+)\s*\(\s*(\w+)\s*\);", main)
    i = 0
    for pat, act, kind in rules:
        # joiner_run only speeds the scanner up.
        if act != "found_syllable": continue
        a, b = parse(pat); eps[start].add(a); accept[b] = (i, kinds.index(kind)); i += 1
    def close(ss):
        ss = set(ss); todo = list(ss)
        while todo:
            for n in eps[todo.pop()]:
                if n not in ss: ss.add(n); todo.append(n)
        return frozenset(ss)
    first = close([start]); ids = {first: 0}; order = [first]; rows = []
    for ss in order:
        row = {}
        for v in range(64):
            to = set().union(*[trans[s].get(v, ()) for s in ss])
            if to:
                to = close(to)
                if to not in ids: ids[to] = len(order); order.append(to)
                row[v] = ids[to]
        hit = [accept[s] for s in ss if s in accept]
        rows.append((min(hit)[1] + 1 if hit else 0, row))
    # Merge states that can't be told apart.
    part = [r[0] for r in rows]
    while True:
        keys = [(part[i], tuple(part[rows[i][1][v]] if v in rows[i][1] else -1 for v in range(64))) for i in range(len(rows))]
        names = {}; nxt = [names.setdefault(k, len(names)) for k in keys]
        if len(names) == len(set(part)): break
        part = nxt
    keep = {}
    for i in range(len(rows)): keep.setdefault(nxt[i], i)
    assert nxt[0] == 0 and len(keep) < 255
    print(name, len(rows), "states, merged to", len(keep))
    return b"".join(bytes([rows[keep[k]][0]] + [nxt[rows[keep[k]][1][v]] + 1 if v in rows[keep[k]][1] else 0 for v in range(64)]) for k in range(len(keep)))
KINDS = {
    "indic": "consonant_syllable vowel_syllable standalone_cluster symbol_cluster broken_cluster non_indic_cluster",
    "khmer": "consonant_syllable broken_cluster non_khmer_cluster",
    "myanmar": "consonant_syllable broken_cluster non_myanmar_cluster",
    "use": "virama_terminated_cluster sakot_terminated_cluster standard_cluster number_joiner_terminated_cluster numeral_cluster symbol_cluster hieroglyph_cluster broken_cluster non_cluster"}
machines = [(n.upper() + "_SYLLABLES", b64(machine(n, [n + "_" + k for k in v.split()]))) for n, v in KINDS.items()]

pairs = lambda m: " ".join(f"{a:X} {b:X}" for a, b in sorted(m.items()))
items = [("SCRIPTS", " ".join(scripts)), ("CHAR_PROPS", b64(body)), ("DECOMPOSITIONS", b64(d)), ("BRACKETS", pairs(pair)), ("MIRRORED", b64(pairs(mirror).encode())),
         ("BAD_VOWELS", b64("\n".join(bad).encode())), ("ARABIC_FORMS", b64("\n".join(arab).encode())), ("ARABIC_LIGATURES", "|".join(lig))] + machines
doc = """Character data for shaping, ordering and wrapping text; see THIRD-PARTY.md.
CHAR_PROPS: kinds of ten bytes (category, combining class, script, bidi class, joining type, Indic
category and position, universal category, flags, line-break class), then runs of code points.
*_SYLLABLES: syllable grammars as tables of 65-byte rows, one per state.
From HarfBuzz and the Unicode Character Database.
Generated by tools/gen_shaping.py; don't edit."""
with open(os.path.join(out, "unicode.blood"), "w") as f:
    f.write("".join("/// " + l + "\n" for l in doc.splitlines()) + "namespace bloodpdf\n")
    for n, s in items: f.write(f'\nconst {n}: str = "{s}"\n')
