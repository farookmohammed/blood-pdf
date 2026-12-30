"""Makes ../bloodpdf/src/data/text_fixtures.blood: small fonts, and what shaping, ordering and line breaking should give.

usage: gen_text_fixtures.py NOTO_DIR SHAPE_REFERENCE BidiCharacterTest.txt LineBreakTest.txt OUTDIR

NOTO_DIR holds the Noto fonts named below (NAME.ttf). SHAPE_REFERENCE is the program built from shape_reference.cc.
The two text files are those of the Unicode Character Database. Needs fontTools.
"""
import base64, io, os, random, subprocess, sys, tempfile, zlib
from fontTools import subset
from fontTools.ttLib import TTFont

noto, reference, bidi, breaks, out = sys.argv[1:]
b64 = lambda b: base64.b64encode(zlib.compress(b, 9)).decode()

# font, script, right to left, words
WORDS = [
    ("NotoSans", "Latn", 0, "office affluent AVATAR e\u0301q\u0323\u0307 1\u20442"),
    ("NotoNaskhArabic", "Arab", 1, "السلام لا بسم الله مُحَمَّدٌ می\u200cخ ۱۲"),
    ("NotoSansHebrew", "Hebr", 1, "שָׁלוֹם בְּרֵאשִׁית"),
    ("NotoSansDevanagari", "Deva", 0, "हिन्दी क्षत्रिय कर्मचारी श्री र्क्कि क्\u200dष क्\u200cष ि"),
    ("NotoSansBengali", "Beng", 0, "কো ক্ষ লেখা র্ক"),
    ("NotoSansTamil", "Taml", 0, "மொழி கொ ஸ்ரீ"),
    ("NotoSansKhmer", "Khmr", 0, "ខ្មែរ ស្ត្រី កោ"),
    ("NotoSansMyanmar", "Mymr", 0, "မြန်မာ ကြောင်း"),
    ("NotoSansThai", "Thai", 0, "น้ำ ที่ ปู่"),
    ("NotoSansSinhala", "Sinh", 0, "සිංහල ක්\u200dර කෝ"),
    ("NotoSansBalinese", "Bali", 0, "ᬅᬓ᭄ᬱᬭ ᬓᭀ"),
    ("NotoSansSyriac", "Syrc", 1, "ܫܠܡܐ ܕܐ \u070fܐܒ"),
]
fonts = []; rows = []
tmp = tempfile.mkdtemp()
for name, script, rtl, words in WORDS:
    o = subset.Options(); o.layout_features = ["*"]; o.hinting = False; o.name_IDs = [0, 6, 13]; o.notdef_outline = True; o.glyph_names = False
    f = TTFont(os.path.join(noto, name + ".ttf"))
    s = subset.Subsetter(o); s.populate(text=words + " \u25cc"); s.subset(f)
    for t in ("DSIG", "STAT", "gasp", "meta"):
        if t in f: del f[t]
    p = os.path.join(tmp, name + ".ttf"); f.save(p)
    fonts.append((name, open(p, "rb").read()))
    for w in words.split(" ") + [words]:
        for features in ("", "liga=0,kern=0") if name == "NotoSans" else ("",):
            rows.append((p, name, script, rtl, features, " ".join(f"{ord(c):X}" for c in w)))
inp = os.path.join(tmp, "in.txt")
open(inp, "w").write("".join(f"{p}|{s}||{r}|{ft}|{t}||\n" for p, n, s, r, ft, t in rows))
res = subprocess.run([reference, inp], capture_output=True, text=True, check=True).stdout.split("\n")
vectors = "\n".join(f"{n}|{s}|{r}|{ft}|{t}|{e.strip()}" for (p, n, s, r, ft, t), e in zip(rows, res))

random.seed(1)
lines = [l for l in open(bidi, encoding="utf-8").read().split("\n") if l and l[0] != "#"]
order = "\n".join(random.sample(lines, 600))
lines = [l.split("\t")[0].split("#")[0].strip().replace("\u00f7", "/").replace("\u00d7", "+") for l in open(breaks, encoding="utf-8").read().split("\n") if l.strip() and l[0] != "#"]
wrap = "\n".join(random.sample(lines, 600) + lines[-120:])

# A Type 1 font: boxes for A, V, f, i, the ligature fi and a Cyrillic letter.
def crypt(b, r, lead=b"\0\0\0\0"):
    o = bytearray()
    for c in lead + b:
        c ^= r >> 8; o.append(c); r = ((c + r) * 52845 + 22719) & 0xFFFF
    return bytes(o)
def num(n):
    if -107 <= n <= 107: return bytes([n + 139])
    if n > 0: return bytes([247 + (n - 108 >> 8), n - 108 & 255])
    return bytes([251 + (-n - 108 >> 8), -n - 108 & 255])
def glyph(w, *boxes):
    s = num(0) + num(w) + b"\x0d"; x = y = 0
    for a, b, c, d in boxes:
        s += num(a - x) + num(b - y) + b"\x15" + num(c - a) + b"\x06" + num(d - b) + b"\x07" + num(a - c) + b"\x06" + b"\x09"; x, y = a, d
    return s + b"\x0e"
G = {".notdef": glyph(500), "space": glyph(250), "A": glyph(700, (50, 0, 650, 700)), "V": glyph(700, (50, 0, 650, 700)), "f": glyph(300, (30, 0, 270, 700)),
     "i": glyph(250, (80, 0, 170, 480)), "fi": glyph(520, (30, 0, 270, 700), (330, 0, 490, 480)), "question": glyph(450, (50, 0, 400, 700)), "afii10024": glyph(800, (50, 0, 750, 700))}
clear = b"""%!PS-AdobeFont-1.0: TestType1
11 dict begin
/FontInfo 3 dict dup begin /ItalicAngle 0 def /isFixedPitch false def end readonly def
/FontName /TestType1 def /PaintType 0 def /FontType 1 def /FontMatrix [0.001 0 0 0.001 0 0] readonly def
/Encoding StandardEncoding def /FontBBox {0 0 800 700} readonly def currentdict end
currentfile eexec\r"""
priv = b"dup /Private 8 dict dup begin /RD {string currentfile exch readstring pop} def /ND {def} def /NP {put} def /BlueValues [] def /password 5839 def /lenIV 4 def\n2 index /CharStrings %d dict dup begin\n" % len(G)
for n, s in G.items():
    e = crypt(s, 4330); priv += b"/%s %d RD " % (n.encode(), len(e)) + e + b" ND\n"
priv += b"end end readonly put noaccess put dup /FontName get exch definefont pop mark currentfile closefile\n"
seg = lambda k, b: bytes([128, k]) + len(b).to_bytes(4, "little") + b
pfb = seg(1, clear) + seg(2, crypt(priv, 55665, b"test")) + seg(1, (b"0" * 64 + b"\n") * 8 + b"cleartomark\n") + b"\x80\x03"
afm = """StartFontMetrics 4.1
FontName TestType1
CapHeight 700
Ascender 720
Descender -200
C 102 ; WX 300 ; N f ; B 30 0 270 700 ; L i fi ;
KPX A V -120
EndFontMetrics
"""
with open(os.path.join(out, "text_fixtures.blood"), "w") as f:
    f.write("""/// For the tests only: parts of Noto fonts (SIL Open Font License 1.1, see THIRD-PARTY.md), and results to
/// compare with. The shapes come from HarfBuzz, the orders and line breaks from the Unicode Character Database.
/// Generated by tools/gen_text_fixtures.py; don't edit.
namespace bloodpdf
""")
    f.write(f'\nconst SHAPE_FONT_NAMES: str = "{" ".join(n for n, _ in fonts)}"\n')
    whole = b"".join(len(d).to_bytes(4, "big") + d for _, d in fonts)
    for n, d in (("SHAPE_FONTS", whole), ("SHAPE_CASES", vectors.encode()), ("BIDI_CASES", order.encode()), ("BREAK_CASES", wrap.encode()), ("FX_PFB", pfb), ("FX_AFM", afm.encode())):
        f.write(f'\nconst {n}: str = "{b64(d)}"\n'); print(n, len(b64(d)))
