#!/usr/bin/env python3
"""Writes bloodpdf/src/data/picture_fixtures.blood: BMP, GIF and TIFF files made by Pillow with the
pixels Pillow reads from them, and barcodes that zxing-cpp has read back correctly.

Needs Pillow, numpy and zxing-cpp. The argument is the path of the bpdf program, which makes the
barcodes: what is kept here is only what another program could read.
"""
import base64, io, os, subprocess, sys, tempfile, zlib
import numpy as np
import zxingcpp
from PIL import Image, ImageDraw

BPDF = os.path.abspath(sys.argv[1])
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bloodpdf", "src", "data", "picture_fixtures.blood")
pack = lambda d: base64.b64encode(zlib.compress(bytes(d), 9)).decode()

W, H = 27, 19
base = Image.new("RGB", (W, H), (250, 240, 200))
draw = ImageDraw.Draw(base)
draw.ellipse((3, 2, 18, 15), fill=(200, 30, 40))
draw.rectangle((14, 8, 25, 17), fill=(20, 90, 220))
draw.line((0, 18, 26, 0), fill=(0, 0, 0))
px = np.array(base)
px[:4, :, 1] = np.arange(W) * 9
base = Image.fromarray(px)
alpha = base.convert("RGBA")
alpha.putalpha(Image.fromarray((np.add.outer(np.arange(H), np.arange(W)) * 5).astype("uint8")))
few = base.quantize(13)

pictures = []
def add(name, im, kind, mode, **k):
    f = io.BytesIO()
    im.save(f, kind, **k)
    got = Image.open(io.BytesIO(f.getvalue()))
    got.load()
    a = np.array(got.convert(mode))
    rest, see = (a[:, :, :3], a[:, :, 3]) if mode == "RGBA" else (a, np.zeros(0, "uint8"))
    pictures.append("|".join([name, str(1 if rest.ndim == 2 else rest.shape[2]), pack(f.getvalue()), pack(rest.tobytes()), pack(see.tobytes())]))

add("BMP 24", base, "BMP", "RGB", dpi=(144, 144))
add("BMP 32", alpha, "BMP", "RGB")
add("BMP 8", few, "BMP", "RGB")
add("BMP 1", base.convert("1"), "BMP", "RGB")
add("GIF", few, "GIF", "RGB", interlace=0)
add("GIF interlaced", few, "GIF", "RGB", interlace=1)
add("GIF see-through", few, "GIF", "RGBA", transparency=2)
for c in ("raw", "packbits", "tiff_lzw", "tiff_adobe_deflate"):
    add("TIFF " + c, base, "TIFF", "RGB", compression=c, dpi=(144, 144))
add("TIFF gray", base.convert("L"), "TIFF", "L", compression="tiff_lzw")
add("TIFF palette", few, "TIFF", "RGB", compression="packbits")
add("TIFF CMYK", base.convert("CMYK"), "TIFF", "CMYK", compression="tiff_lzw")
add("TIFF alpha", alpha, "TIFF", "RGBA", compression="tiff_lzw")
add("TIFF ahead", base, "TIFF", "RGB", compression="tiff_lzw", tiffinfo={317: 2})
for c in ("raw", "group3", "group4", "tiff_ccitt"):
    add("TIFF 1 bit " + c, base.convert("1"), "TIFF", "L", compression=c)

codes = []
with tempfile.TemporaryDirectory() as tmp:
    for kind, level, text in [
        ("Qr", 0, "01234567"), ("Qr", 1, "HELLO WORLD"), ("Qr", 3, "https://example.com/a?b=c"),
        ("Qr", 2, "Grüße, 漢字"), ("Qr", 1, "A long one. " * 20),
        ("Pdf417", -1, "PDF417 test 0123456789012345"), ("Pdf417", 5, "Größe"),
        ("DataMatrix", -1, "123456"), ("DataMatrix", -1, "Data Matrix, with some text"), ("DataMatrix", -1, "ABC" * 60),
        ("Code128", -1, "Code-128 1234567890"), ("Code39", -1, "CODE 39"), ("Codabar", -1, "40156"),
        ("Ean13", -1, "400638133393"), ("Ean8", -1, "9638507"), ("UpcA", -1, "03600029145"),
    ]:
        p = os.path.join(tmp, "b.png")
        subprocess.run([BPDF, "barcode", p, kind, text] + ([str(level)] if level >= 0 else []), check=True)
        im = Image.open(p).convert("L")
        big = im.resize((im.width, im.height * 3), 0) if kind == "Pdf417" else im
        read = [r.text for r in zxingcpp.read_barcodes(big)]
        assert any(text in t for t in read), (kind, text, read)
        a = (np.array(im)[2::4, 2::4] == 0).astype("uint8")
        if kind in ("Code128", "Code39", "Codabar", "Ean13", "Ean8", "UpcA"):
            a = a[a.shape[0] // 2:a.shape[0] // 2 + 1, 10:-10]
        else:
            a = a[4:-4, 4:-4]
        codes.append("|".join([kind.lower(), str(level), text, str(a.shape[1]), str(a.shape[0]), pack(a.tobytes())]))

with open(out, "w", encoding="utf-8") as f:
    f.write("/// Written by tools/gen_picture_fixtures.py. Do not edit.\nnamespace bloodpdf\n\n")
    f.write('pub const FX_PICTURES: str = r#"' + "\n".join(pictures) + '"#\n\n')
    f.write('pub const FX_BARCODES: str = r#"' + "\n".join(codes) + '"#\n')
print(len(pictures), "pictures,", len(codes), "barcodes")
