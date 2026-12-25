#!/usr/bin/env python3
"""Writes bloodpdf/src/data/fixtures.blood: small files made by other programs, with the
result those programs give, for the tests.

Needs Pillow, numpy, fontTools, reportlab, pikepdf, pypdfium2, pyhanko and openssl, OpenJPEG,
libtiff, qpdf. The argument is the path of the jbig2enc program.
"""
import base64, io, os, subprocess, sys, tempfile, zlib
import numpy as np
from PIL import Image, ImageDraw

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bloodpdf", "src", "data", "fixtures.blood")
tmp = tempfile.mkdtemp()
P = lambda n: os.path.join(tmp, n)
run = lambda *a, **k: subprocess.run(a, check=True, capture_output=True, **k).stdout
items = []
def add(name, data):
    items.append((name, base64.b64encode(zlib.compress(bytes(data), 9)).decode()))

# A smooth colour picture with an edge in it, and a black and white one.
y, x = np.mgrid[0:23, 0:37]
rgb = np.stack([x * 6 + 10, y * 9 + 20, 200 - x * 3 - y * 2], -1).astype("uint8")
rgb[8:14, 10:20] = (240, 30, 40)
pic = Image.fromarray(rgb)
bw = Image.new("1", (61, 40), 1); dr = ImageDraw.Draw(bw)
dr.ellipse((5, 5, 40, 34), fill=0); dr.rectangle((30, 12, 57, 20), fill=0); dr.line((0, 39, 60, 0), fill=0)
for i in range(3): dr.text((44, 24), "ab", fill=0)
add("FX_BITS", (1 - np.asarray(bw).astype("uint8")).tobytes())
add("FX_RGB", rgb.tobytes())

# JPEG
for n, kw in (("BASE", dict(subsampling=2, quality=90)), ("PROG", dict(subsampling=0, quality=90, progressive=True))):
    b = io.BytesIO(); pic.save(b, "JPEG", **kw); add("FX_JPEG_" + n, b.getvalue())
    add(f"FX_JPEG_{n}_RGB", np.asarray(Image.open(io.BytesIO(b.getvalue()))).tobytes())
# PNG
b = io.BytesIO(); pic.quantize(16).save(b, "PNG", bits=4); add("FX_PNG_PAL", b.getvalue())
add("FX_PNG_PAL_RGB", np.asarray(Image.open(io.BytesIO(b.getvalue())).convert("RGB")).tobytes())
pic.save(P("a.png")); run("convert", P("a.png"), "-interlace", "PNG", "-depth", "16", "png48:" + P("b.png")); add("FX_PNG_16", open(P("b.png"), "rb").read())
# JPEG 2000, lossless
pic.save(P("a.ppm")); run("opj_compress", "-i", P("a.ppm"), "-o", P("a.jp2"), "-n", "3"); add("FX_JP2", open(P("a.jp2"), "rb").read())
# Fax
Image.fromarray(~np.asarray(bw)).save(P("a.tif"), compression="group4")  # 1 is black
for n, o in (("G4", ["g4"]), ("G3", ["g3:1d"]), ("G32", ["g3:2d"])):
    run("tiffcp", "-r", "1000", "-c", *o, P("a.tif"), P("f.tif"))
    t = Image.open(P("f.tif")); d = open(P("f.tif"), "rb").read()
    add("FX_FAX_" + n, d[t.tag_v2[273][0]:t.tag_v2[273][0] + t.tag_v2[279][0]])
    assert t.tag_v2.get(266, 1) == 1
# JBIG2
bw.save(P("a.png")); d = tempfile.mkdtemp()
add("FX_JBIG2_GEN", run(sys.argv[1], "-p", P("a.png")))
run(sys.argv[1], "-p", "-s", "-b", P("sym"), P("a.png"))
add("FX_JBIG2_GLOBALS", open(P("sym.sym"), "rb").read()); add("FX_JBIG2_SYM", open(P("sym.0000"), "rb").read())

# Fonts drawn here, so nobody's copyright applies: A is a triangle, B a box, C is made of both.
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
order = [".notdef", "space", "A", "B", "C"]
def shape(pen, pts):
    pen.moveTo(pts[0]); [pen.lineTo(p) for p in pts[1:]]; pen.closePath()
tri = [(50, 0), (300, 700), (550, 0)]; box = [(100, 0), (100, 500), (400, 500), (400, 0)]
adv = {".notdef": (500, 0), "space": (250, 0), "A": (600, 50), "B": (500, 100), "C": (1100, 50)}
def common(fb, name):
    fb.setupHorizontalMetrics(adv); fb.setupHorizontalHeader(ascent=800, descent=-200)
    fb.setupNameTable(dict(familyName="Test", styleName="Regular", psName=name)); fb.setupOS2(sTypoAscender=800, usWinAscent=800, usWinDescent=200, sCapHeight=700, sxHeight=500, version=4, fsType=0)
fb = FontBuilder(1000, isTTF=True); fb.setupGlyphOrder(order); fb.setupCharacterMap({32: "space", 65: "A", 66: "B", 67: "C", 0x416: "C"})
g = {}
for n in order:
    pen = TTGlyphPen(g)
    if n == "A": shape(pen, tri)
    if n == "B": shape(pen, box)
    if n == "C": pen.addComponent("A", (1, 0, 0, 1, 0, 0)); pen.addComponent("B", (1, 0, 0, 1, 600, 0))
    g[n] = pen.glyph()
fb.setupGlyf(g); common(fb, "TestTT"); fb.setupPost()
from fontTools.ttLib import newTable
from fontTools.ttLib.tables._k_e_r_n import KernTable_format_0
k = newTable("kern"); k.version = 0; s = KernTable_format_0(); s.version = 0; s.coverage = 1; s.format = 0; s.apple = False; s.tupleIndex = None; s.kernTable = {("A", "B"): -100}; k.kernTables = [s]; fb.font["kern"] = k
fb.save(P("t.ttf")); add("FX_TTF", open(P("t.ttf"), "rb").read())
fb = FontBuilder(1000, isTTF=False); fb.setupGlyphOrder(order); fb.setupCharacterMap({32: "space", 65: "A", 66: "B", 67: "C"})
cs = {}
for n in order:
    pen = T2CharStringPen(adv[n][0], None)
    if n in "AC": shape(pen, tri)
    if n == "B": shape(pen, box)
    if n == "C": shape(pen, [(a + 600, c) for a, c in box])
    cs[n] = pen.getCharString()
fb.setupCFF("TestCF", {"FullName": "TestCF"}, cs, {}); common(fb, "TestCF"); fb.setupPost(); fb.save(P("t.otf")); add("FX_OTF", open(P("t.otf"), "rb").read())

# Documents by other producers.
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import reportlab.rl_config; reportlab.rl_config.invariant = 1
pdfmetrics.registerFont(TTFont("TT", P("t.ttf")))
c = canvas.Canvas(P("r.pdf"), pagesize=(200, 200))
c.setTitle("Fixture"); c.setFont("Helvetica", 12); c.drawString(20, 170, "Hello from ReportLab"); c.setFont("TT", 20); c.drawString(20, 140, "ABC BA")
c.bookmarkPage("p1"); c.addOutlineEntry("Top", "p1", 0); c.showPage(); c.setFont("Times-Roman", 12); c.drawString(20, 170, "Second page (2)"); c.save()
r = open(P("r.pdf"), "rb").read(); add("FX_PDF_RL", r)
for n, a in (("RC4_40", ["--allow-weak-crypto", "--encrypt", "usr", "own", "40", "--"]), ("RC4_128", ["--allow-weak-crypto", "--encrypt", "usr", "own", "128", "--use-aes=n", "--"]),
             ("AES_128", ["--allow-weak-crypto", "--encrypt", "usr", "own", "128", "--use-aes=y", "--"]), ("AES_256", ["--encrypt", "usr", "own", "256", "--"]),
             ("OBJSTM", ["--object-streams=generate"]), ("LINEAR", ["--linearize"])):
    run("qpdf", "--static-id", *(["--static-aes-iv"] if "AES" in n else []), *a, P("r.pdf"), P("q.pdf")); add("FX_PDF_" + n, open(P("q.pdf"), "rb").read())

# A drawing and what PDFium makes of it.
from reportlab.lib.colors import Color
c = canvas.Canvas(P("d.pdf"), pagesize=(120, 120))
c.setFillColorRGB(.2, .4, .8); c.rect(10, 70, 40, 40, fill=1, stroke=0)
c.setStrokeColorRGB(.8, .1, .1); c.setLineWidth(5); c.setLineJoin(1); c.circle(85, 90, 18, fill=0)
c.setDash([8, 4]); c.setLineWidth(3); c.line(10, 62, 110, 62); c.setDash()
c.saveState(); p = c.beginPath(); p.circle(30, 35, 20); c.clipPath(p, stroke=0); c.linearGradient(10, 15, 50, 55, [Color(1, 0, 0), Color(0, 0, 1)]); c.restoreState()
c.setFillColor(Color(0, .6, 0, alpha=.5)); c.rect(35, 80, 40, 25, fill=1, stroke=0)
c.radialGradient(85, 35, 20, [Color(1, 1, 0), Color(0, .3, 0)], extend=False)
c.setFillGray(0); c.setFont("Helvetica-Bold", 14); c.drawString(20, 3, "Render"); c.save()
import pypdfium2
add("FX_DRAW", open(P("d.pdf"), "rb").read()); add("FX_DRAW_RGB", np.asarray(pypdfium2.PdfDocument(P("d.pdf"))[0].render(scale=1).to_pil().convert("RGB")).tobytes())

# Signatures: a test key with a certificate, and files signed by pyHanko.
ssl = lambda *a: run("openssl", *a)
ssl("req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", P("r.key"), "-out", P("r.crt"), "-subj", "/CN=Test RSA", "-days", "36500")
for k, curve in (("e", "prime256v1"), ("e3", "secp384r1"), ("e5", "secp521r1")):
    ssl("req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:" + curve, "-nodes", "-keyout", P(k + ".key"), "-out", P(k + ".crt"), "-subj", "/CN=Test EC", "-days", "36500")
from pyhanko.pdf_utils.incremental_writer import IncrementalPdfFileWriter
from pyhanko.sign import signers
for n, k, pss, h in (("RSA", "r", False, "sha256"), ("PSS", "r", True, "sha512"), ("EC", "e", False, "sha384"), ("EC384", "e3", False, "sha384"), ("EC521", "e5", False, "sha512")):
    s = signers.SimpleSigner.load(P(k + ".key"), P(k + ".crt"), prefer_pss=pss); o = io.BytesIO()
    signers.sign_pdf(IncrementalPdfFileWriter(io.BytesIO(r)), signers.PdfSignatureMetadata(field_name="Sig", md_algorithm=h, reason="Testing"), signer=s, output=o); add("FX_SIGNED_" + n, o.getvalue())
    if not pss: add("FX_PEM_" + n, open(P(k + ".key"), "rb").read() + open(P(k + ".crt"), "rb").read())

with open(out, "w") as f:
    f.write("/// Files made by other programs, and their contents according to those programs, for the tests.\n/// The keys in here are throwaway test keys. Generated by tools/gen_fixtures.py; don't edit.\nnamespace bloodpdf\n")
    for n, s in items: f.write(f'\nconst {n}: str = "{s}"\n')
print(len(items), "fixtures,", os.path.getsize(out), "bytes")
