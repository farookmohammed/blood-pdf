#!/usr/bin/env python3
"""Writes bloodpdf/src/data/codec_fixtures.blood: small files in the rarer image formats and in
Brotli, made by other programs, for the tests.

Needs Pillow, numpy, brotli, jbig2dec, and OpenJPEG's opj_compress and opj_decompress. The arguments are the
paths of the cjpeg and djpeg programs of libjpeg-turbo 3, of OpenJPH's ojph_compress, of jbig2enc's
jbig2, of the brotli program, and of simple_dec_irv97_64x64_yuv.jph from
github.com/aous72/jp2k_test_codestreams.
"""
import base64, os, struct, subprocess, sys, tempfile, zlib
import brotli
import numpy as np
from PIL import Image, ImageDraw

CJPEG, DJPEG, OJPH, JBIG2, BROTLI, REFINED = map(os.path.abspath, sys.argv[1:7])
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bloodpdf", "src", "data", "codec_fixtures.blood")
tmp = tempfile.mkdtemp()
P = lambda n: os.path.join(tmp, n)
run = lambda *a, **k: subprocess.run(a, check=True, capture_output=True, **k).stdout
read = lambda n: open(P(n), "rb").read()
items = []
def add(name, data): items.append((name, base64.b64encode(zlib.compress(bytes(data), 9)).decode()))

# Brotli: words of its dictionary, changed in several ways, and bytes that aren't text.
text = ("The time of the World, the government and the information. THE UNITED STATES; Российская "
        "Федерация 中文. " * 3 + "However, such as these languages, <div>http://www.example.com</div>").encode()
text += bytes(i * i % 251 for i in range(600))
add("FX_BR_TEXT", text)
add("FX_BR_11", brotli.compress(text, quality=11, lgwin=22))
add("FX_BR_1", brotli.compress(text, quality=1, lgwin=16))
add("FX_BR_LARGE", run(BROTLI, "-c", "-q", "9", "--large_window=26", input=text))

# The colour picture of gen_fixtures.py, with 8 and 12 bits.
y, x = np.mgrid[0:23, 0:37]
rgb = np.stack([x * 6 + 10, y * 9 + 20, 200 - x * 3 - y * 2], -1).astype("uint8")
rgb[8:14, 10:20] = (240, 30, 40)
Image.fromarray(rgb).save(P("a.ppm"))
deep = (rgb.astype(int) * 4095 // 255).astype(">u2")
open(P("deep.ppm"), "wb").write(b"P6\n37 23\n4095\n" + deep.tobytes())
def pixels(name):
    _, _, _, top, data = parse(read(name))
    return data if top < 256 else np.clip(np.round(np.frombuffer(data, ">u2").astype(int) * 255 / top), 0, 255).astype("uint8").tobytes()
def parse(d):
    head = [l for l in d[:200].split(b"\n") if l[:1] != b"#"]
    w, h = map(int, head[1].split())
    n = 3 if head[0] == b"P6" else 1
    top = int(head[2])
    return head[0], w, h, top, d[-w * h * n * (2 if top > 255 else 1):]
for n, src, how in (("ARITH", "a.ppm", ["-arithmetic", "-sample", "2x2", "-restart", "1"]),
                    ("ARITH_PROG", "a.ppm", ["-arithmetic", "-progressive", "-sample", "1x1"]),
                    ("DEEP", "deep.ppm", ["-precision", "12", "-sample", "1x1"]),
                    ("DEEP_ARITH", "deep.ppm", ["-precision", "12", "-arithmetic", "-progressive", "-sample", "1x1"])):
    run(CJPEG, "-quality", "90", *how, "-outfile", P("j.jpg"), P(src))
    run(DJPEG, "-pnm", "-outfile", P("j.ppm"), P("j.jpg"))
    add("FX_JPEG_" + n, read("j.jpg")); add(f"FX_JPEG_{n}_RGB", pixels("j.ppm"))

# High-throughput JPEG 2000: without loss, and with loss in tiles. What OpenJPEG makes of the second.
run(OJPH, "-i", P("a.ppm"), "-o", P("h.j2c"), "-reversible", "true", "-colour_trans", "true", "-num_decomps", "2")
add("FX_HT", read("h.j2c"))
run(OJPH, "-i", P("a.ppm"), "-o", P("i.j2c"), "-colour_trans", "true", "-qstep", "0.01", "-num_decomps", "2",
    "-tile_size", "{20,11}", "-prog_order", "RPCL", "-block_size", "{8,16}")
run("opj_decompress", "-i", P("i.j2c"), "-o", P("i.ppm"))
add("FX_HT_LOSSY", read("i.j2c")); add("FX_HT_LOSSY_RGB", pixels("i.ppm"))
# A larger one with refinement passes, and every eighth pixel. It says that it's RGB, but its chroma
# is subsampled, so OpenJPEG takes it for YCC.
add("FX_HT_REFINED", open(REFINED, "rb").read())
run("opj_decompress", "-i", REFINED, "-o", P("r.ppm"))
add("FX_HT_REFINED_RGB", np.frombuffer(pixels("r.ppm"), "uint8").reshape(288, 352, 3)[::8, ::8].tobytes())

# Packet headers moved from the tiles to the main header (PPM) or to the tile header (PPT).
run("opj_compress", "-i", P("a.ppm"), "-o", P("p.j2k"), "-n", "3", "-t", "20,23", "-SOP", "-EPH")
def moved(d, main):
    sot = d.index(b"\xff\x90")
    tiles, heads, at = [], [], sot
    while d[at:at + 2] == b"\xff\x90":
        size = struct.unpack(">I", d[at + 6:at + 10])[0]
        part = d[at:at + size]; at += size
        sod = part.index(b"\xff\x93")
        packets = part[sod + 2:].split(b"\xff\x91\x00\x04")[1:]
        head, body = b"", b""
        for p in packets:
            cut = p.index(b"\xff\x92") + 2
            head += p[2:cut]; body += p[cut:]
        tiles.append((part[:sod], head, body)); heads.append(head)
    front = d[:sot].replace(b"\xff\x52\x00\x0c\x06", b"\xff\x52\x00\x0c\x04")
    assert front != d[:sot]
    if main:
        # Split in the middle of a tile's headers, with the second marker first.
        all_heads = b"".join(struct.pack(">I", len(h)) + h for h in heads)
        cut = len(all_heads) // 3
        for i, part in ((1, all_heads[cut:]), (0, all_heads[:cut])):
            front += b"\xff\x60" + struct.pack(">HB", len(part) + 3, i) + part
    for start, head, body in tiles:
        if not main:
            for i, part in ((1, head[5:]), (0, head[:5])):
                start += b"\xff\x61" + struct.pack(">HB", len(part) + 3, i) + part
        whole = start + b"\xff\x93" + body
        front += whole[:6] + struct.pack(">I", len(whole)) + whole[10:]
    return front + b"\xff\xd9"
for n, main in (("PPM", True), ("PPT", False)):
    open(P("q.j2k"), "wb").write(moved(read("p.j2k"), main))
    run("opj_decompress", "-i", P("q.j2k"), "-o", P("q.ppm"))
    assert parse(read("q.ppm"))[4] == rgb.tobytes()
    add("FX_JPX_" + n, read("q.j2k"))

# JBIG2 with every segment header before the data, two pages.
def segments(d, at):
    while at < len(d):
        start = at
        assert d[at + 4] & 64 == 0 and d[at + 5] >> 5 < 5
        at += 7 + (d[at + 5] >> 5)
        size = struct.unpack(">I", d[at:at + 4])[0]; at += 4
        yield d[start:at], d[at:at + size]
        at += size
for i in (1, 2):
    im = Image.new("1", (90, 40), 1); dr = ImageDraw.Draw(im)
    for k in range(3): dr.text((4 + k, 2 + 12 * k), "abcabc" if i == 1 else "cba", fill=0)
    im.save(P(f"b{i}.png"))
d = run(JBIG2, "-s", "-t", "0.97", P("b1.png"), P("b2.png"))
parts = list(segments(d, 13))
# What jbig2dec makes of the first page: a file with only the segments of that page and the shared one.
open(P("b.jb2"), "wb").write(d[:9] + struct.pack(">I", 1) + b"".join(h + b for h, b in parts if h[-5] < 2))
run("jbig2dec", "-t", "pbm", "-o", P("b.pbm"), P("b.jb2"))
add("FX_JB_BITS", (np.asarray(Image.open(P("b.pbm")).convert("L")) < 128).astype("uint8").tobytes())
add("FX_JB_RANDOM", d[:8] + b"\x00" + d[9:13] + b"".join(p[0] for p in parts) + b"".join(p[1] for p in parts))

with open(out, "w") as f:
    f.write("/// Small files in the rarer image formats, made by other programs, for the tests. Generated by\n/// tools/gen_codec_fixtures.py; don't edit.\nnamespace bloodpdf\n")
    for n, s in items: f.write(f'\nconst {n}: str = "{s}"\n')
print(len(items), "fixtures,", os.path.getsize(out), "bytes")
