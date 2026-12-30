"""Makes ../bloodpdf/src/data/outlines.blood, the outlines for text whose font isn't embedded.

usage: gen_outlines.py FONTDIR ../bloodpdf/src/data

FONTDIR holds DroidSansFallback.ttf (Android), Arimo.ttf and Tinos.ttf (github.com/google/fonts) and the
Noto fonts named below (github.com/notofonts/notofonts.github.io). Needs fontTools.

Characters are packed in blocks of 256, each compressed on its own:
  units per em / 8 (2 bytes, big endian), the number of glyphs less one, and for each glyph the low byte of
  its character and its advance; then for each glyph twice the number of contours, and for each contour its
  number of points, or, for a glyph put together from others, twice their number plus one, and the numbers of
  the others; then a bit per point that says whether it's on the curve; then all x steps and all y steps.
Numbers are variable-length, steps zigzag-coded and relative to the point before. Shared parts of Chinese
characters and Korean syllables are numbered from PARTS in the order they are first needed.
"""
import base64, os, sys, zlib
from fontTools.ttLib import TTFont

src, out = sys.argv[1], sys.argv[2]
OTHERS = """NotoNaskhArabic NotoSansThai NotoSansLao NotoSansDevanagari NotoSansBengali NotoSansGurmukhi NotoSansGujarati
NotoSansOriya NotoSansTamil NotoSansTelugu NotoSansKannada NotoSansMalayalam NotoSansSinhala NotoSansKhmer NotoSansMyanmar
NotoSerifTibetan NotoSansArmenian NotoSansGeorgian NotoSansEthiopic NotoSansSyriac NotoSansThaana NotoSansMongolian
NotoSansCherokee NotoSansCanadianAboriginal DroidSansFallback NotoSansMath NotoSansSymbols2 NotoSansSymbols""".split()

def vi(n):
    o = bytearray()
    while n > 127: o.append(n & 127 | 128); n >>= 7
    o.append(n); return bytes(o)
def zz(n): return vi(n * 2 if n >= 0 else -n * 2 - 1)

PARTS = 0x110000
parts = {}      # name in the Droid font: number

def load(name):
    t = TTFont(os.path.join(src, name + ".ttf"))
    return t, t["head"].unitsPerEm, t.getBestCmap()

def block(glyphs):
    """glyphs: (low byte, font, units, glyph name)"""
    units = {g[2] for g in glyphs}
    upm = units.pop() if len(units) == 1 else 1000
    head = bytearray((upm // 8).to_bytes(2, "big") + bytes([len(glyphs) - 1]))
    shape = bytearray(); on = []; xs = bytearray(); ys = bytearray()
    for low, t, u, n in glyphs:
        k = upm / u
        head += bytes([low]) + vi(round(t["hmtx"][n][0] * k))
        g = t["glyf"][n]
        pts, ends, flags = g.getCoordinates(t["glyf"])
        x = y = 0
        if g.isComposite() and "Droid" in t["name"].getDebugName(1):
            shape += vi(len(g.components) * 2 + 1)
            for c in g.components:
                assert not hasattr(c, "transform") and k == 1
                if c.glyphName not in parts: parts[c.glyphName] = PARTS + len(parts)
                shape += vi(parts[c.glyphName] - PARTS); xs += zz(c.x); ys += zz(c.y)
            continue
        shape += vi(len(ends) * 2); at = 0
        for e in ends:
            shape += vi(e + 1 - at); at = e + 1
        for (px, py), f in zip(pts, flags):
            a, b = round(px * k), round(py * k)
            xs += zz(a - x); ys += zz(b - y); x, y = a, b
            on.append(f & 1)
    bits = bytearray()
    for i in range(0, len(on), 8): bits.append(sum(b << j for j, b in enumerate(on[i:i + 8])))
    return bytes(head + shape + bits + xs + ys)

def pack(sources, keep):
    """Blocks of the characters `keep` accepts; earlier fonts win."""
    blocks = {}
    for name in sources:
        t, u, cmap = load(name)
        for cp, n in cmap.items():
            if cp > 0x20 and keep(cp): blocks.setdefault(cp >> 8, {}).setdefault(cp & 255, (cp & 255, t, u, n))
    data = ""; index = []
    for b in sorted(blocks):
        s = base64.b64encode(zlib.compress(block([blocks[b][k] for k in sorted(blocks[b])]), 9)).decode()
        index.append(f"{b:X} {len(s)}"); data += s
    return " ".join(index), data

letters = lambda c: 0xA0 <= c < 0x600 or 0x1D00 <= c < 0x2300 or 0x2500 <= c < 0x2700 or 0xFB00 <= c < 0xFB50
sans, serif = pack(["Arimo"], letters), pack(["Tinos"], letters)
rest = pack(OTHERS, lambda c: c < 0x3400 and c >= 0x500 or 0x4E00 <= c < 0xE000 or 0xF900 <= c < 0x10000)
droid, units, _ = load("DroidSansFallback")
data = rest[1]; index = [rest[0]]
names = list(parts)
for n in names:     # parts can have parts
    if droid["glyf"][n].isComposite():
        for c in droid["glyf"][n].components:
            if c.glyphName not in parts: parts[c.glyphName] = PARTS + len(parts); names.append(c.glyphName)
for at in range(0, len(parts), 256):
    names = sorted(parts, key=parts.get)[at:at + 256]
    s = base64.b64encode(zlib.compress(block([(i, droid, units, n) for i, n in enumerate(names)]), 9)).decode()
    index.append(f"{(PARTS + at) >> 8:X} {len(s)}"); data += s
rest = " ".join(index), data
with open(os.path.join(out, "outlines.blood"), "w") as f:
    f.write("""/// Outlines for text whose font isn't embedded: Arimo and Tinos for Latin, Greek, Cyrillic and Hebrew, Droid
/// Sans Fallback for Chinese, Japanese and Korean, and Noto fonts for the rest (see THIRD-PARTY.md).
/// The indexes give each block of 256 characters and how much of the data it takes.
/// Generated by tools/gen_outlines.py; don't edit.
namespace bloodpdf
""")
    for n, (i, d) in (("SANS", sans), ("SERIF", serif), ("REST", rest)):
        print(n, len(i.split()) // 2, "blocks,", len(d), "bytes")
        f.write(f'\nconst OUTLINES_{n}_INDEX: str = "{i}"\nconst OUTLINES_{n}: str = "{d}"\n')
