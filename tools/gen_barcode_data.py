#!/usr/bin/env python3
"""Writes bloodpdf/src/barcode_data.blood: the bar patterns of PDF417.

usage: gen_barcode_data.py PDFIUM_CHECKOUT

The table is the one of ISO/IEC 15438, taken from PDFium's fxbarcode (Apache License 2.0, ZXing and
Barcode4J authors).
"""
import pathlib, re, sys

root = pathlib.Path(sys.argv[1])
s = (root / "fxbarcode/pdf417/BC_PDF417.cpp").read_text()
s = s[s.index("kCodewordTable = {"):]
v = re.findall(r"0x([0-9a-fA-F]+)", s[: s.index("};")])
assert len(v) == 3 * 929, len(v)
v = [int(x, 16) & 0xFFFF for x in v]
out = ["/// Bar patterns of PDF417, made by tools/gen_barcode_data.py. Four hex digits a pattern, whose", "/// 17th bit is always set; three clusters of 929.", "namespace bloodpdf", ""]
out.append("const PDF417_BARS: [str; 3] = [" + ", ".join('"' + "".join("%04x" % x for x in v[i * 929:(i + 1) * 929]) + '"' for i in range(3)) + "]")
(pathlib.Path(__file__).resolve().parent.parent / "bloodpdf/src/barcode_data.blood").write_text("\n".join(out) + "\n")
