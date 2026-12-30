#!/usr/bin/env python3
"""Writes the generated files of the JavaScript engine: bloodpdf/src/js/tables.blood from the
`// js ...` lines above its built-in functions, and normal.blood from Python's Unicode data.

    python3 tools/gen_js_tables.py

The lines are, for a function `fn name(mut j: Js, t: Val, a: Args) -> Val fails { Stop }`:

    // js class Name/2 : Parent        a constructor, with its length and what it inherits from
    // js Array.prototype.push/1       a method; without a holder it is a global function
    // js get Map.prototype.size       a getter; `set` likewise
    // js internal/1                   not reachable by name; made with `native_fn`
    // js alias Set.prototype.keys = values
    // js proto Name : Parent "Tag"    a prototype without a constructor
    // js object Math "Tag"            a global object

and, for the objects a PDF gives its scripts, above `fn name(mut j: Js, id: u32, a: Args) -> Val`:

    // pdf app.alert                   a method; `// pdf AFSimple` is a global function
    // pdf get app.language            a property's getter; `set` likewise
    // pdf set-by host_ignore Document: author title     setters that share one function
    // pdf all-by host_blank Document: layout zoom       getters and setters
    // pdf calls-by host_nothing Document: addLink       methods
    // pdf const border s "solid"      a constant of a global object
"""
import glob, os, re, unicodedata

here = os.path.dirname(os.path.abspath(__file__))
src = os.path.join(here, "..", "bloodpdf", "src", "js")

RESERVED = """break case catch class const continue debugger default delete do else enum export extends
false finally for function if import in instanceof new null return super switch this throw true try typeof
var void while with await implements interface let package private protected public static yield""".split()
SPECIAL = {"empty": "", "proto": "__proto__", "newtarget": "new.target", "home": "%home", "args": "%args"}

files = sorted(f for f in glob.glob(src + "/**/*.blood", recursive=True)
               if os.path.basename(f) not in ("tables.blood", "normal.blood"))
text = {f: open(f, encoding="utf-8").read() for f in files}

atoms, syms = set(), set()
for s in text.values():
    atoms |= set(re.findall(r"\b[AK]_([A-Za-z_][A-Za-z_0-9]*)\b", s))
    syms |= set(re.findall(r"\bSYM_([A-Za-z]+)\b", s))
syms |= {"iterator", "asyncIterator", "hasInstance", "toPrimitive", "toStringTag", "species", "isConcatSpreadable",
         "unscopables", "match", "matchAll", "replace", "search", "split"}

natives = []      # (fn name, internal length or None)
installs = []     # (holder, member, fn, len, how)
protos = []       # (name, parent, tag, ctor fn, len, hidden)
objects = []      # (name, tag)
aliases = []
members = {}      # (class, name) -> [getter, setter, method]
host_fns = []
consts = []       # (object, name, value)
line = re.compile(r"^// js (.+)$")
pdf_line = re.compile(r"^// pdf (.+)$")
pdf_fn = re.compile(r"^(?:pub |priv )?fn ([a-z_0-9]+)\(mut j: Js, id: u32, a: Args\) -> Val fails")
fn = re.compile(r"^(?:pub |priv )?fn ([a-z_0-9]+)\(mut j: Js, t: Val, a: Args\) -> Val fails")


def member(path):
    m = re.fullmatch(r"(?:([A-Za-z_0-9]+)(\.prototype)?\.)?([^.]+)", path)
    if not m:
        raise SystemExit("bad path " + path)
    return m[1], bool(m[2]), m[3]


def host_member(path, at, name):
    h, _, m = path.rpartition(".")
    row = members.setdefault((h, m), [None, None, None])
    assert row[at] is None, path
    row[at] = name


for f in files:
    held = []
    waiting = []
    for row in text[f].split("\n"):
        m = pdf_line.match(row)
        if m:
            d = m[1]
            p = re.fullmatch(r"(get|set|all|calls)-by (\w+) (\w+): (.+)", d)
            if p:
                for w in p[4].split():
                    if p[1] == "calls":
                        host_member(p[3] + "." + w, 2, p[2])
                    else:
                        if p[1] != "get":
                            host_member(p[3] + "." + w, 1, p[2])
                        if p[1] != "set":
                            host_member(p[3] + "." + w, 0, p[2])
            elif d.startswith("const "):
                p = re.fullmatch(r"const (\w+) (\w+) (.+)", d)
                consts.append((p[1], p[2], p[3]))
            else:
                waiting.append(d)
            continue
        m = pdf_fn.match(row)
        if m:
            host_fns.append(m[1])
            for d in waiting:
                if d.startswith("get "):
                    host_member(d[4:], 0, m[1])
                elif d.startswith("set "):
                    host_member(d[4:], 1, m[1])
                else:
                    host_member(d, 2, m[1])
        if row and not row.startswith("//"):
            waiting = []
        m = line.match(row)
        if m:
            d = m[1]
            if d.startswith("proto "):
                p = re.fullmatch(r"proto (\w+)(?: : (\w+))?(?: \"(.*)\")?", d)
                protos.append((p[1], p[2], p[3], None, 0, False))
            elif d.startswith("object "):
                p = re.fullmatch(r"object (\w+)(?: \"(.*)\")?", d)
                objects.append((p[1], p[2]))
            elif d.startswith("alias "):
                p = re.fullmatch(r"alias (\S+) = (\S+)", d)
                aliases.append((p[1], p[2]))
            else:
                held.append(d)
            continue
        m = fn.match(row)
        if m and held:
            name = m[1]
            own = 0
            for d in held:
                if d.startswith("internal/"):
                    own = int(d[9:])
                elif d.startswith("class "):
                    p = re.fullmatch(r"class (\w+)/(\d+)(?: : (\w+))?( hidden)?", d)
                    protos.append((p[1], p[3], None, name, int(p[2]), bool(p[4])))
                elif d.startswith(("get ", "set ")):
                    installs.append((d[4:], name, 0 if d[0] == "g" else 1, d[:3]))
                else:
                    p = re.fullmatch(r"(\S+)/(\d+)( readonly)?", d)
                    if not p:
                        raise SystemExit("bad line " + d)
                    installs.append((p[1], name, int(p[2]), "readonly" if p[3] else "method"))
            natives.append((name, own))
        if row and not row.startswith("//"):
            held = []

names = [p[0] for p in protos]
assert len(set(names)) == len(names), [n for n in names if names.count(n) > 1]
fns = [n for n, _ in natives]
assert len(set(fns)) == len(fns), [n for n in fns if fns.count(n) > 1]


def camel(s):
    return "".join(w[:1].upper() + w[1:] for w in s.split("_"))


def quote(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("$", "$$") + '"'


def key(n):
    if n.startswith("@@"):
        syms.add(n[2:])
        return "KEY_SYM | SYM_" + n[2:]
    if n == "__proto__":
        return "K_proto"
    if re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", n):
        atoms.add(n)
        return "K_" + n
    return "j.intern(%s).to_u64()" % quote(n)


body = []
for i, (n, parent, tag, ctor, size, hidden) in enumerate(protos):
    up = "P_%s" % parent if parent else "NO"
    body.append("    j.add_proto(P_%s, %s, %s)" % (n, up, quote(tag or "")))
for n, parent, tag, ctor, size, hidden in protos:
    if ctor:
        up = "P_%s" % parent if parent else "NO"
        body.append("    j.add_ctor(P_%s, %s, %s, .%s, %d, %s)" % (n, up, quote(n), camel(ctor), size, "true" if hidden else "false"))
for n, tag in objects:
    body.append("    let o_%s = j.add_object(%s, %s)" % (n.lower(), quote(n), quote(tag or "")))


def holder(h, proto):
    if h is None:
        return "cp(j.global)"
    if h in names:
        return ("j.protos[P_%s]" if proto or not next(p for p in protos if p[0] == h)[3] else "j.ctors[P_%s]") % h
    if any(h == o[0] for o in objects):
        return "o_" + h.lower()
    raise SystemExit("unknown holder " + h)


chunks = []
for path, name, size, how in installs:
    h, proto, m = member(path)
    where = holder(h, proto)
    shown = "[Symbol.%s]" % m[2:] if m.startswith("@@") else m
    if how in ("get", "set"):
        body.append("    j.add_accessor(%s, %s, %s, .%s, %s)" % (where, key(m), quote(shown), camel(name), "true" if how == "set" else "false"))
    else:
        body.append("    j.add_method(%s, %s, %s, .%s, %d, %s)" % (where, key(m), quote(shown), camel(name), size, "CONFIG" if how == "readonly" else "HIDDEN"))
for to, of in aliases:
    h, proto, m = member(to)
    if "." not in of:
        of = to[: to.rindex(".") + 1] + of
    h2, proto2, m2 = member(of)
    body.append("    j.add_alias(%s, %s, %s, %s)" % (holder(h, proto), key(m), holder(h2, proto2), key(m2)))

order = RESERVED + ["empty"] + sorted(a for a in atoms if a not in RESERVED and a != "empty")
out = ["/// JavaScript: names and built-in functions, by number.",
       "/// Generated by tools/gen_js_tables.py; don't edit.", "namespace bloodpdf.js", ""]
words = [quote(SPECIAL.get(a, a)) for a in order]
out.append("const ATOM_NAMES: [str; %d] = [" % len(words))
for i in range(0, len(words), 10):
    out.append("    " + ", ".join(words[i:i + 10]))
out.append("]")
out.append("")
for i, a in enumerate(order):
    out.append("pub const A_%s: u32 = %d" % (a, i))
    out.append("pub const K_%s: u64 = %d" % (a, i))
out.append("")
sy = sorted(syms)
out.append("const SYMBOL_NAMES: [str; %d] = [%s]" % (len(sy), ", ".join(quote(s) for s in sy)))
for i, s in enumerate(sy):
    out.append("pub const SYM_%s: u64 = %d" % (s, i))
out.append("")
for i, n in enumerate(names):
    out.append("pub const P_%s: u64 = %d" % (n, i))
out.append("const PROTOS: u64 = %d" % len(names))
out.append("")
out.append("@derive(Copy, Eq)")
out.append("pub enum Native {")
out += ["    " + camel(n) for n in fns]
out += ["}", ""]
out.append("/// How many arguments an internal function takes.")
out.append("fn native_length(f: Native) -> u32 {")
out.append("    match f {")
for n, k in natives:
    if k:
        out.append("        .%s => %d" % (camel(n), k))
out += ["        _ => 0", "    }", "}", ""]
out.append("fn Js.native(mut j: Js, f: Native, t: Val, a: Args) -> Val fails { Stop } {")
out.append("    match f {")
out += ["        .%s => %s(mut j, t, a)?" % (camel(n), n) for n in fns]
out += ["    }", "}", ""]
out.append("fn Js.install(mut j: Js) {")
out += body
out += ["}", ""]
out.append("@derive(Copy, Eq)")
out.append("pub enum HostFn {")
out += ["    None"] + ["    " + camel(n) for n in host_fns]
out += ["}", ""]
out.append("fn Js.host_run(mut j: Js, f: HostFn, id: u32, a: Args) -> Val fails { Stop } {")
out.append("    match f {")
out += ["        .None => .Undef"] + ["        .%s => %s(mut j, id, a)?" % (camel(n), n) for n in host_fns]
out += ["    }", "}", ""]
classes = []
for h, _ in members:
    if h and h not in classes:
        classes.append(h)
objs = []
for o, _, _ in consts:
    if o not in objs:
        objs.append(o)
for i, c in enumerate(classes + objs):
    out.append("pub const W_%s: u8 = %d" % (c, i))
out.append("pub const HOST_CLASSES: [str; %d] = [%s]" % (len(classes + objs), ", ".join(quote(c) for c in classes + objs)))
out.append("/// Class, name, getter, setter, method.")
out.append("const HOST_MEMBERS: [(u8, str, HostFn, HostFn, HostFn); %d] = [" % len(members))
for (h, m), row in members.items():
    for n in row:
        assert n is None or n in host_fns, n
    out.append("    (%s, %s, %s)," % ("W_" + h if h else "255", quote(m), ", ".join("." + (camel(n) if n else "None") for n in row)))
out += ["]", ""]
out.append("const HOST_CONSTS: [(u8, str, str); %d] = [" % len(consts))
for o, m, v in consts:
    out.append("    (W_%s, %s, %s)," % (o, quote(m), quote(v)))
out += ["]", ""]
open(os.path.join(src, "tables.blood"), "w", encoding="utf-8").write("\n".join(out))

# Normal forms.
canon, compat, marks = [], [], []
for c in range(0x80, 0x30000):
    if 0xAC00 <= c < 0xD7A4 or 0xD800 <= c < 0xE000 or 0xF0000 <= c:
        continue
    ch = chr(c)
    d = unicodedata.normalize("NFD", ch)
    k = unicodedata.normalize("NFKD", ch)
    if d != ch:
        canon.append((c, d))
    if k != d:
        compat.append((c, k))
    if unicodedata.combining(ch):
        marks.append((c, unicodedata.combining(ch)))
pairs = []
for c, _ in canon:
    raw = unicodedata.decomposition(chr(c))
    if raw and not raw.startswith("<"):
        p = [int(x, 16) for x in raw.split()]
        if len(p) == 2 and unicodedata.normalize("NFC", chr(c)) == chr(c):
            pairs.append((p[0], p[1], c))
pairs.sort()


def table(name, rows, doc):
    flat = []
    for c, s in rows:
        flat.append("%X=%s" % (c, "".join("%X " % ord(x) for x in s).strip()) if isinstance(s, str) else "%X=%X" % (c, s))
    t = ";".join(flat)
    return ["/// " + doc, 'const %s: str = "%s"' % (name, t), ""]


out = ["/// JavaScript: Unicode normal forms, from the Unicode Character Database %s." % unicodedata.unidata_version,
       "/// Generated by tools/gen_js_tables.py; don't edit.", "namespace bloodpdf.js", ""]
out += table("NORMAL_CANON", canon, "Characters and what they come apart into.")
out += table("NORMAL_COMPAT", compat, "The same for the looser forms, where that differs.")
out += table("NORMAL_MARKS", marks, "The classes of combining marks.")
out += table("NORMAL_PAIRS", [(a << 0 | 0, "") for a in []] or [], "Unused.")[:0]
out += ["/// Pairs that join: first, second, result.",
        'const NORMAL_PAIRS: str = "%s"' % ";".join("%X %X=%X" % p for p in pairs), ""]
open(os.path.join(src, "normal.blood"), "w", encoding="utf-8").write("\n".join(out))
print(len(fns), "functions,", len(order), "atoms,", len(names), "prototypes,", len(canon), len(compat), "decompositions")
