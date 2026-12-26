# Features compared with PDFBox and PDFium

"Done" means implemented and checked, by the tests in this repository or by the comparisons with
other programs at the end of this page. "Partial" and "Missing" are the known gaps. The library covers the main areas of both references, but not everything in them.

## Done

| Area | What works |
| --- | --- |
| Reading | Cross-reference tables and streams, hybrid files, object streams, incremental updates, rebuilding damaged files |
| Writing | Full rewrite, compressed object streams, incremental update, removal of unused objects |
| Filters | Flate, LZW, ASCIIHex, ASCII85, RunLength (read and write), PNG and TIFF predictors |
| Encryption | RC4 40 to 128 bit, AES-128, AES-256 (revisions 2 to 6), user and owner passwords, permissions, crypt filters, attachments-only encryption |
| Encryption to certificates | RSA (PKCS#1 v1.5 and OAEP), P-256, P-384, P-521 and X25519 recipients; several per file, each with their own permissions; RC4, AES-128, AES-256; envelopes that older programs locked with RC2, DES or triple DES |
| Pages | Add, move, remove, rotate, crop, import, extract, split, merge, overlay, several per sheet |
| Merging | Carries over form fields, layers, links, bookmarks, named destinations, labels, attachments and structure |
| Fonts, reading | Type 1, CFF, TrueType, Type 0 with embedded or predefined CMaps, Type 3, the standard 14 |
| Fonts, writing | Standard 14; TrueType with subsetting and kerning; OpenType CFF, embedded whole |
| Text | Extraction in content or position order, areas, words, search with boxes, web links, right-to-left text |
| Images, reading | JPEG (baseline, progressive, CMYK), JPEG 2000, JBIG2, CCITT G3 and G4, PNG |
| Images, writing | JPEG, PNG, CCITT G4; soft masks for transparency |
| Rendering | Paths, clipping, all blend modes, groups, soft masks, tiling patterns, shading types 1 to 7, all function types, annotations, layers |
| Colour | Device, CalGray, CalRGB, Lab, ICC matrix and grey profiles, Indexed, Separation, DeviceN |
| Creating | Text, wrapped and justified text, paths, gradients, patterns, spot colours, transparency, images, forms, tagged content |
| Annotations | List, add, remove, flatten; appearances for markup, note, shape, line, ink, free text and stamp |
| Forms | Read, fill, reset, create, flatten; text, checkbox, radio, choice, button, signature fields; FDF and XFDF in and out |
| Signatures | Verify and create; RSA (PKCS#1 and PSS) and ECDSA P-256, P-384, P-521; PAdES and CMS; several per file |
| Document | Bookmarks, destinations, actions, page labels, properties, XMP, attachments, layers, structure tree |

## Partial

| Area | Limit |
| --- | --- |
| Signatures | Checks that the data is intact and matches the certificate's key. Does not decide if a certificate should be trusted, and does not check revocation or add timestamps |
| Signing keys | PEM files without a password only. The private-key arithmetic isn't constant-time, so don't sign on a machine where others can measure timing |
| Encryption to certificates | Private keys as PEM or DER without a password; no PKCS#12 (.p12, .pfx) files. One set of recipients per file. Doesn't check whether a certificate is expired, trusted or meant for encryption |
| Integrity codes | The ISO 32004 code that some PDF 2.0 files carry isn't checked, and isn't renewed when such a file is changed |
| Colour | ICC profiles based on lookup tables use the alternate or device colour space |
| New text | One glyph per character: no ligatures, Arabic joining or Indic shaping |
| Substitute fonts | The standard 14 are built in. Chinese, Japanese, Korean and other text without an embedded font needs a font passed in `RenderOptions.fallbacks` |
| Repair | A few badly broken files that PDFium opens don't open here |

## Missing

- Running JavaScript, and XFA forms (PDFium has both as options)
- PDF/A validation (PDFBox's preflight)
- Printing, and progressive rendering that can be paused
- Embedding Type 1 fonts in new documents
- Brotli filter, arithmetic-coded and 12-bit JPEG, high-throughput JPEG 2000, random-access JBIG2 files
- Writing JPEG 2000 or JBIG2

## How it was checked

`blood test` runs 77 tests. Besides those, the command line tool was run against the public test
files of pdf.js (1,134) and PDFium, on 2026-12-25:

| Check | Result |
| --- | --- |
| Rewrite each of 1,111 files, plainly and packed or encrypted; compare the first two pages and their text in PDFium, and run `qpdf --check` | 1,065 with no difference or complaint. 11 of the rest need a password and 4 have no usable content list. The others are damaged files, files that PDFium draws differently from run to run, or ones where a reference tool failed |
| Merge 518 files in 80 groups; compare up to three pages of each file in PDFium | 519 pages checked and identical in groups with no difference; one page differed, in a file PDFium doesn't draw the same way twice. 3 groups couldn't be compared |
| Text of the merged files, encrypted, read by PDFBox (10 groups) | Same as from the source files |
| Text compared with PDFium | At least 98% the same characters in 1,044 of 1,110 files |
| First page rendered at 72 dpi, compared with PDFium on 1,362 pages | About 70% differ in under 0.5% of pixels, 85% in under 2%. The larger differences that were looked at were mostly missing Asian fonts or places where PDFium departs from the specification |
| Files encrypted here to RSA (1024 to 4096 bit), P-256, P-384, P-521 and X25519 certificates, alone and together, with all three ciphers; opened with every recipient's key in pyHanko, and with the RSA keys in PDFBox (2026-12-26) | All open with the right text. PDFBox doesn't support the other key types; PDFium doesn't support certificates at all |
| Four certificate-encrypted files from PDFBox's own tests, AES-128 and AES-256, with and without readable metadata | All open with the right text |
| Signatures checked with pyHanko, both ways | All valid; a tampered file is detected |
