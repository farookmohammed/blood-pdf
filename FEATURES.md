# Features compared with PDFBox and PDFium

"Done" means implemented and checked, by the tests in this repository or by the comparisons with
other programs at the end of this page. "Partial" and "Missing" are the known gaps. The library covers the main areas of both references, but not everything in them.

## Done

| Area | What works |
| --- | --- |
| Reading | Cross-reference tables and streams, hybrid files, object streams, incremental updates, rebuilding damaged files |
| Writing | Full rewrite, compressed object streams, incremental update, removal of unused objects |
| Filters | Flate, LZW, ASCIIHex, ASCII85, RunLength (read and write), Brotli (read), PNG and TIFF predictors |
| Encryption | RC4 40 to 128 bit, AES-128, AES-256 (revisions 2 to 6), user and owner passwords, permissions, crypt filters, attachments-only encryption |
| Encryption to certificates | RSA (PKCS#1 v1.5 and OAEP), P-256, P-384, P-521 and X25519 recipients; several per file, each with their own permissions; RC4, AES-128, AES-256; envelopes that older programs locked with RC2, DES or triple DES; attachments with recipients of their own; private keys from PEM, DER and PKCS#12 (.p12, .pfx) files, with or without a password; recipients can be checked for trust, expiry and intended use |
| Integrity codes | The ISO/TS 32004 codes of AES-256 files, in the trailer or in a signature: checked on opening, renewed on saving, and added to new files on request. A file with a wrong code doesn't open unless asked to |
| Pages | Add, move, remove, rotate, crop, import, extract, split, merge, overlay, several per sheet |
| Merging | Carries over form fields, layers, links, bookmarks, named destinations, labels, attachments and structure |
| Fonts, reading | Type 1, CFF, TrueType, Type 0 with embedded or predefined CMaps, Type 3, the standard 14 |
| Fonts, writing | Standard 14; TrueType and OpenType CFF, both cut down to the glyphs used; Type 1 (PFB and PFA), with kerning and ligatures from its AFM file |
| New text, all scripts | OpenType shaping: ligatures, kerning, mark placement, Arabic, Syriac and Mongolian joining, the Indic scripts, Khmer, Myanmar, Tibetan, Thai, Hangul and the rest of the Universal Shaping Engine's scripts; font features and languages can be chosen. Mixed directions by the Unicode bidirectional algorithm, line breaks by Unicode's rules. The text can be copied and searched |
| Text without an embedded font | Built-in outlines for the standard 14 and for Chinese, Japanese, Korean, Greek, Cyrillic, Hebrew, Arabic, Thai, the main Indic scripts and about fifteen others, upright and vertical. Fonts passed in `RenderOptions.fallbacks` are still used |
| Text | Extraction in content or position order, areas, words, search with boxes, web links, right-to-left text |
| Images, reading | JPEG (baseline, progressive, arithmetic-coded, 12-bit, CMYK), JPEG 2000 with the high-throughput kind, JBIG2 (sequential and random-access files), CCITT G3 and G4, PNG, BMP, GIF, TIFF |
| Images, writing | JPEG, JPEG 2000 (with and without loss), JBIG2 (without loss; pages share repeated shapes), PNG, CCITT G4; soft masks for transparency |
| Repair | Damaged cross-reference tables, page trees, catalogs, objects and streams; lost pages are found again |
| Rendering | Paths, clipping, all blend modes, groups, soft masks, tiling patterns, shading types 1 to 7, all function types, annotations, layers. In one go, or in steps that can be paused, shown and stopped |
| Printing | Page choice, copies, odd and even, reverse, scaling, several per sheet, booklets, two-sided, grey; print-only and screen-only layers and annotations; the document's print permissions. Output as PDF, PostScript (Level 2 or 3) or PWG Raster; to files, and to network printers over IPP or a raw socket |
| Colour | Device, CalGray, CalRGB, Lab, ICC matrix, grey and lookup-table profiles (versions 2 and 4), Indexed, Separation, DeviceN |
| Creating | Text, wrapped and justified text, paths, gradients, patterns, spot colours, transparency, images, forms, tagged content |
| Annotations | List, add, remove, flatten; appearances for markup, note, shape, line, ink, free text and stamp |
| Forms | Read, fill, reset, create, flatten; text, checkbox, radio, choice, button, signature fields; FDF and XFDF in and out |
| JavaScript | An engine of its own, for the language as of ECMAScript 2023, with the limits listed below. Document, page, field, annotation and timer scripts; the `app`, `Doc`, `Field`, `Annot`, `util`, `color` and other objects that PDFium has, and Acrobat's `AF…` functions for formatting, checking and calculating. A script can't reach files or the network: what it asks for, such as an alert, a printout or an e-mail, comes back as an event for your program. Time and memory are limited |
| XFA forms | Static and dynamic ones: data merging, layout over pages, tables, repeated and growing parts, rich text, pictures, all kinds of fields, FormCalc and JavaScript, picture clauses in many locales, validation. Fill in by name, or by mouse and keys; draw, save with the new data, or flatten to an ordinary PDF |
| Barcodes | QR code, PDF417, Data Matrix, Code 128, Code 39, EAN-13, EAN-8, UPC-A and Codabar, in XFA forms and on any page |
| Signatures | Verify and create; RSA (PKCS#1 and PSS) and ECDSA P-256, P-384, P-521; PAdES and CMS; several per file; signing keys from PEM, DER and PKCS#12 files, with or without a password |
| Signature trust | Certificate chains to the roots you choose (RFC 5280: expiry, intended use, constraints, policies), CRLs and OCSP answers, RFC 3161 time stamps on signatures and on documents, and validation data stored in the file, so that a signature stays valid after its certificate expires |
| PDF/A validation | ISO 19005 parts 1 to 4, levels 1a, 1b, 2a, 2b, 2u, 3a, 3b, 3u, 4, 4e and 4f. Reports each broken rule with its place, under veraPDF's rule numbers |
| PDF/A conversion | Existing files to any of those levels. Embeds fonts, sets colour profiles, removes transparency for part 1, and mends structure, annotations, metadata and damaged streams. Lists what it changed, and claims PDF/A only in a file that passes the validator |
| Document | Bookmarks, destinations, actions, page labels, properties, XMP, attachments, layers, structure tree |

## Partial

| Area | Limit |
| --- | --- |
| JavaScript | No modules, `Intl`, `SharedArrayBuffer`, `Atomics`, `FinalizationRegistry` or resizable buffers. Regular expressions know the general categories of `\p{…}` but not scripts, and not the set operations of the `v` flag. In functions with old-style `arguments`, assigning to `arguments[0]` doesn't change the parameter. Acrobat's objects go as far as PDFium's; the many that only Acrobat has are missing |
| XFA forms | A form whose font isn't in the file is laid out with a substitute, so its text can take more room than planned. No signing of XFA data, no web service connections, and submitting only reports what would be sent |
| Signature trust | The library has no network access, so it writes the requests and reads the answers, and you send them; the command line does so over plain HTTP. Brings no list of trusted roots. No DSA, and no choice of accepted certificate policies |
| Private keys | The arithmetic with private keys takes the same steps whatever the key is, but Blood doesn't promise that compiled code keeps it that way. AES uses lookup tables, whose timing can tell something about the key to others on the same machine |
| Encryption to certificates | Someone who may only open the attachments can't open a document whose pages are encrypted to others |
| Colour | ICC profiles are applied with their perceptual tables, as PDFium does; the rendering intent a page asks for is ignored |
| Printing | A side with transparency, gradients or patterns goes into PostScript as one picture. No encrypted connections (`ipps`), printer sign-in, finding printers on the network, or drivers for printers that take only a maker's own format |
| New text | Horizontal only. Thai, Lao, Khmer and Myanmar lines break at spaces or, in words too long for a line, between syllables, because there is no dictionary. Variable fonts are used in their default form, and Apple's own layout tables (`morx`, `kerx`) aren't read |
| Embedding Type 1 | The whole font is embedded, and one embedded font shows up to 255 different glyphs |
| Text without an embedded font | One weight per script, and Chinese, Japanese and Korean in a sans-serif style only. Chinese characters take one regional shape, and the rarest ones are missing. Arabic letters stored unjoined are drawn unjoined |
| PDF/A validation | What a machine can't judge, such as whether tags describe the content well, isn't checked |
| PDF/A conversion | Text whose font isn't in the file needs a font passed in `PdfaOptions.fallbacks`, unless a built-in one has its characters. Levels 1a, 2a and 3a need a file that has tags already; tags aren't made up. 4f needs an attached file. A page that can't be kept otherwise, such as one with transparency in part 1, becomes a picture with its text behind it. Encryption goes, signatures lose their effect, and scripts and other actions that PDF/A forbids are removed |
| Images | Samples of more than 8 bits are reduced to 8. An image made from a JBIG2 file shows its first page. Our JBIG2 files hold no approximated (lossy) shapes, by design |

## Missing

- Lossless and hierarchical JPEG, which PDF doesn't allow, and JPEG 2000 that mixes both kinds of block coding in one block

## How it was checked

`blood test` runs 221 tests. Besides those, the command line tool was run against the public test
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
| Files of pdf.js, PDFium and PDFBox that PDFium opens (2026-12-30) | All open here |
| 2,600 files damaged on purpose in ten ways: cut short, bytes changed, tables or markers removed (2026-12-30) | PDFium alone finds pages in 12, and those that were looked at are pages it counts but can't load. This library opens many more than PDFium, such as all 260 without a cross-reference table where PDFium opens 86 |
| Images of random colours in four real ICC table profiles, compared with PDFium (2026-12-30) | No value more than 2 of 255 apart |
| First pages of the pdf.js and PDFium files printed as PDF, PostScript and PWG Raster (2026-12-30) | Of 1,437 files, 1,393 print; the rest are encrypted, have no pages or forbid printing. PDFium shows the printed PDF like the original in 94%, and the larger differences that were looked at are form fields, which this check didn't have PDFium draw in the original, annotations not marked for printing and print-only layers. Ghostscript reads every PostScript file without an error. `issue16263.pdf`, which has a soft mask of 151 million pixels, takes minutes or fails as PostScript or raster |
| Jobs sent to CUPS's printer simulator, `ippeveprinter`, as PDF, PostScript and PWG Raster; the raster read back with CUPS's own library (2026-12-30) | All accepted, with the paper and sides asked for. No physical printer was tried |
| Brotli: 660 streams from the reference encoder, all qualities and several window sizes (2026-12-30) | All exact |
| 144 JPEGs from libjpeg-turbo 3: 8 and 12 bits, Huffman and arithmetic coding, sequential and progressive (2026-12-30) | 8-bit pixels identical; 12-bit ones within 1 of 255 in grey and 4 in colour |
| About 115 high-throughput JPEG 2000 files, from OpenJPH and public test sets, compared with OpenJPEG (2026-12-30) | Lossless ones exact, the others within 3 of 255. One needs Part 2 of the standard, which neither supports |
| SerenityOS's 120 JBIG2 files, as they are and turned into random-access files (2026-12-30) | All show the right picture |
| Our JPEG 2000 files read by OpenJPEG and PDFium, our JBIG2 files by jbig2dec and PDFium (2026-12-30) | Exact where they should be without loss |
| Shaping compared with HarfBuzz 15.2: 52,975 words in 57 Noto fonts (2026-12-30) | Same glyphs and positions in all |
| HarfBuzz's own test cases, the 5,493 that apply (2026-12-30) | Same but for about 180, which need what is listed as a limit above, very old kerning tables, or a direction that is wrong for the script |
| Unicode's test files: 91,670 cases for text direction and 19,346 for line breaks (2026-12-30) | All as expected |
| 26 pages in as many scripts, read back by PDFium, Poppler and PDFBox (2026-12-30) | Same text, except that PDFium and Poppler swap two Arabic marks in one word |
| First page of 1,036 pdf.js files, before and after adding the built-in outlines (2026-12-30) | 21 changed. Those looked at now show text that was blank before; PDFium leaves some of it blank too |
| PDFium's 46 test files for scripts, its log compared with ours (2026-12-30) | 34 the same. The rest differ in the wording of errors, in properties of its own engine, or in what its test program does |
| PDFium's 35 test files for scripts in XFA forms (2026-12-30) | 30 the same. The rest differ in the wording of errors, the length of saved XML, or a test program's menus |
| PDFium's 268 cases for FormCalc (2026-12-30) | All as expected |
| PDFium's 31 pictures of XFA forms, compared by eye (2026-12-30) | Same but for small differences in fonts |
| test262, the test suite of JavaScript: the language, the built-in objects and Annex B (2026-12-30) | 36,068 pass, 2,096 fail, and 11,190 were left out because they need what is listed as a limit above or is newer than ECMAScript 2023 |
| Scripts and XFA forms of about 1,700 files of pdf.js and PDFium, run and flattened (2026-12-30) | No crash |
| About 1,900 barcodes of random text, read back by zxing-cpp (2026-12-30) | All right |
| Signatures checked with pyHanko, both ways | All valid; a tampered file is detected |
| The chains of NIST's public key test suite (PKITS): 211 of its cases, with expired, revoked, misused and constrained certificates | The same verdict as NIST in all. 38 others were left out, which need DSA or a choice of policies |
| Signatures with time stamps from OpenSSL's authority, stored revocation data and document time stamps, in plain files and files with integrity codes, checked with pyHanko (2026-12-30) | All valid and trusted |
| Integrity codes checked with pyHanko, both ways, in files opened with a password (2026-12-30) | All right; changed files are refused |
| 1,128 pdf.js test files, opened before and after integrity codes were added | No difference |

### PDF/A

The validator was compared with [veraPDF](https://verapdf.org) 1.28.2 on 2026-12-26. A file
counts as the same only if both find exactly the same set of broken rules.

| Files | Same |
| --- | --- |
| veraPDF corpus, with the Isartor and TWG suites, the 2,452 that veraPDF can read | 2,440 |
| pdf.js test files as PDF/A-1a, the 1,030 that veraPDF can read | 899 |
| The same as PDF/A-2a, the 1,077 that veraPDF can read | 951 |
| The same as PDF/A-4, the 1,077 that veraPDF can read | 994 |

188 of the corpus files, which break 227 different rules between them, are part of `blood test`.

The 12 corpus files that differ, by the end of their names:

- `6-2-4-3-t01-fail-h` (2b and 4): veraPDF also reports colours in Type 3 glyphs that are never shown.
- `6-2-8-3-t02-fail-a` (2b): veraPDF adds a second finding for the same JPEG 2000 colour box.
- `6-2-10-4-1-t02-fail-c` (4): veraPDF adds a finding about the Unicode value of code 0.
- `6-2-2-t02-pass-e`, `6-2-2-t03-pass-a` (4): veraPDF rejects these files, which its corpus says pass.
- `6-2-2-t02-fail-a`, `6-3-2-t01-fail-c` (Isartor): veraPDF adds a finding that follows from the first one.
- `6-2-11-3-3-t03-fail-b` (2b): this library also reports a misspelt CMap name.
- `6-2-3-t02-fail-a`, `6-7-3-t05-fail-a` (4) and `A014-pdfa1-fail-a` (TWG): this library reports a problem that veraPDF misses.

veraPDF can't read two more, `6-4-t04-fail-a` (1b) and Isartor's `6-4-t03-fail-a`; this library reports rule 6.4-4 for both.

Among the pdf.js files, most differences that were looked at are damaged fonts or files that the
two programs read differently, and Asian fonts whose characters veraPDF can't map to Unicode.
Not all of them were looked at. Like veraPDF, the validator doesn't check what is drawn inside a
soft mask.

### Conversion to PDF/A

Checked on 2026-12-30 with veraPDF 1.28.2 on the pdf.js test files under 3 MB. "Converted" means that
this library's validator found no broken rule left.

| Level | Files | Converted | veraPDF agrees |
| --- | --- | --- | --- |
| 2b | 1,128 | 1,070 | 1,064 |
| 1b | 1,128 | 1,069 | 1,061 |
| 3u, every second file | 564 | 532 | 526 |
| 4, every second file | 564 | 534 | 532 |
| 2a, files with tags | | 90 | 90 |
| 1a, files with tags | | 87 | 87 |

- At level 2b, 13 files can't be opened: 11 need a password, and two have no catalog or no pages.
  One has a page of 0.004 units. The other 44 have text in a font that isn't in the file and that the built-in fonts can't replace.
  With one Latin, one Japanese and one Chinese font as fallbacks, 24 of 41 such files converted, and veraPDF passed all 24.
- The six that veraPDF rejects at 2b are `issue14881`, `issue7769`, `issue19532`, `issue7544`, `issue4630` and
  `issue9252`. In the first two it can't read the kind of character table that the font has.
- Of the veraPDF corpus files made to break a rule, 1,317 of 1,333 converted at their own level, and veraPDF passed 1,315.
  The others mostly break a limit on length or nesting that can't be mended without changing what the file says.
- First pages drawn by this library before and after conversion to 2b: 10 of 1,115 differ in over 0.2% of pixels.
  The causes looked at were images that PDF/A doesn't let a reader smooth, icons that notes now have, form fields
  drawn again from their value, transfer functions, and text without its font.
