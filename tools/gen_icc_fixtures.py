#!/usr/bin/env python3
"""Writes bloodpdf/src/data/icc_fixtures.blood: small ICC profiles of every lookup-table kind,
with the sRGB colours that Little CMS gives for them, for the tests.

Needs Pillow with Little CMS. The profiles are made up here, so nobody's copyright applies.
"""
import base64, io, itertools, os, struct, zlib
from PIL import Image, ImageCms

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bloodpdf", "src", "data", "icc_fixtures.blood")
pad = lambda b: b + bytes(-len(b) % 4)
fix = lambda x: struct.pack(">i", round(x * 65536))
clip = lambda x: min(max(x, 0.0), 1.0)

def profile(space, pcs, version, tags):
    """One A2B0 tag, the white point and the texts that a valid profile has to have."""
    text = lambda s: b"mluc" + bytes(4) + struct.pack(">II", 1, 12) + b"enUS" + struct.pack(">II", len(s) * 2, 28) + s.encode("utf-16be")
    if version < 4:
        text = lambda s: b"desc" + bytes(4) + struct.pack(">I", len(s) + 1) + s.encode() + bytes(1 + 78)
    all_ = {"desc": text("test"), "wtpt": b"XYZ " + bytes(4) + fix(.9642) + fix(1) + fix(.8249), **tags}
    at, table, body = 132 + 12 * len(all_), b"", b""
    for k, v in all_.items():
        table += k.encode() + struct.pack(">II", at + len(body), len(v)); body += pad(v)
    head = struct.pack(">I4sI4s4s4s12s4s", at + len(body), b"test", version << 24, b"prtr" if space == "CMYK" else b"scnr",
                       space.encode(), pcs.encode(), struct.pack(">6H", 2026, 1, 1, 0, 0, 0), b"acsp")
    head = (head + bytes(68 - len(head)) + fix(.9642) + fix(1) + fix(.8249)).ljust(128, b"\0")
    return head + struct.pack(">I", len(all_)) + table + body

def cmyk_lab(c, m, y, k):
    """A made-up press: lightness and the two hue axes, each 0..1."""
    return clip((1 - .35 * c - .45 * m - .08 * y) * (1 - .9 * k)), clip(.5 + (.3 * m - .2 * c) * (1 - k) * .8), clip(.5 + (.36 * y - .2 * c - .02 * m) * (1 - k) * .8)

def rgb_xyz(r, g, b):
    return (.436 * r + .385 * g + .143 * b) / 2, (.222 * r + .717 * g + .061 * b) / 2, (.014 * r + .097 * g + .714 * b) / 2

def rgb_lab(r, g, b):
    return clip(.3 * r + .6 * g + .1 * b), clip(.5 + .3 * r - .35 * g + .05 * b), clip(.5 + .15 * r + .2 * g - .35 * b)

def points(f, n, g, size, scale=1.0):
    top = 255 if size == 1 else 65535
    vals = [round(v * top * scale) for p in itertools.product(range(g), repeat=n) for v in f(*[x / (g - 1) for x in p])]
    return bytes(vals) if size == 1 else struct.pack(f">{len(vals)}H", *vals)

def mft(f, n, g, size, gamma, scale=1.0):
    unit = fix(1) + fix(0) * 3 + fix(1) + fix(0) * 3 + fix(1)
    head = (b"mft1" if size == 1 else b"mft2") + bytes(4) + bytes([n, 3, g, 0]) + unit
    steps, top = (256, 255) if size == 1 else (17, 65535)
    curve = lambda p: [round((i / (steps - 1)) ** p * top) for i in range(steps)]
    pack = (lambda v: bytes(v)) if size == 1 else (lambda v: struct.pack(f">{len(v)}H", *v))
    if size == 2: head += struct.pack(">HH", steps, steps)
    return head + pack(curve(gamma)) * n + points(f, n, g, size, scale) + pack(curve(1.0)) * 3

def para(kind, *p): return b"para" + bytes(4) + struct.pack(">HH", kind, 0) + b"".join(map(fix, p))
def curv(*v): return pad(b"curv" + bytes(4) + struct.pack(f">I{len(v)}H", len(v), *v))

def mab(f, n, g, a, mid, matrix, b, size=2):
    body, at = b"", {}
    def put(k, v):
        nonlocal body
        at[k] = 32 + len(body); body += pad(v)
    put("B", b * 3)
    if matrix: put("matrix", b"".join(map(fix, matrix)))
    if mid: put("M", mid * 3)
    if f:
        put("clut", bytes([g] * n).ljust(16, b"\0") + bytes([size, 0, 0, 0]) + points(f, n, g, size))
        put("A", a * n)
    o = [at.get(k, 0) for k in ("B", "matrix", "M", "clut", "A")]
    return b"mAB " + bytes(4) + bytes([n, 3, 0, 0]) + struct.pack(">5I", *o) + body

srgb = para(3, 2.4, 1 / 1.055, .055 / 1.055, 1 / 12.92, .04045)
kinds = {
    # Version 2 tables pack Lab so that 0xFF00 is the top.
    "CMYK16": ("CMYK", "Lab ", 2, mft(cmyk_lab, 4, 5, 2, 1.0, 65280 / 65535)),
    "CMYK8": ("CMYK", "Lab ", 2, mft(cmyk_lab, 4, 4, 1, 1.2)),
    "RGB16": ("RGB ", "XYZ ", 2, mft(rgb_xyz, 3, 5, 2, 2.2)),
    "MAB_LAB": ("RGB ", "Lab ", 4, mab(rgb_lab, 3, 5, para(0, 1.4), curv(), (1, 0, 0, 0, .9, 0, 0, 0, .9, 0, .05, .05), curv())),
    "MAB_CMYK": ("CMYK", "Lab ", 4, mab(cmyk_lab, 4, 4, curv(), None, None, curv(0, 65535), 1)),
    "MAB_XYZ": ("RGB ", "XYZ ", 4, mab(None, 3, 0, None, srgb, tuple(x / 2 for x in (.436, .385, .143, .222, .717, .061, .014, .097, .714)) + (0, 0, 0), curv())),
}
items = []
add = lambda name, data: items.append((name, base64.b64encode(zlib.compress(bytes(data), 9)).decode()))
srgb_profile = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB"))
for name, (space, pcs, version, table) in kinds.items():
    p = profile(space, pcs, version, {"A2B0": table})
    n = 4 if space == "CMYK" else 3
    steps = (0, 37, 128, 200, 255) if n == 4 else (0, 20, 64, 128, 190, 230, 255)
    colours = list(itertools.product(steps, repeat=n))
    im = Image.frombytes("CMYK" if n == 4 else "RGB", (len(colours), 1), bytes(v for c in colours for v in c))
    t = ImageCms.ImageCmsTransform(ImageCms.ImageCmsProfile(io.BytesIO(p)), srgb_profile, im.mode, "RGB",
                                   ImageCms.Intent.PERCEPTUAL, flags=ImageCms.Flags.NOOPTIMIZE)
    add("ICC_" + name, p); add(f"ICC_{name}_RGB", t.apply(im).tobytes())

with open(out, "w") as f:
    f.write("/// ICC profiles and what Little CMS makes of them, for the tests. Generated by\n"
            "/// tools/gen_icc_fixtures.py; don't edit.\nnamespace bloodpdf\n")
    for n, d in items: f.write(f'\nconst {n}: str = "{d}"\n')
