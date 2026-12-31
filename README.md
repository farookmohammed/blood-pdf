# bloodpdf

[![CI](https://github.com/farookmohammed/blood-pdf/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/farookmohammed/blood-pdf/actions/workflows/ci.yml)

A PDF library written in [Blood](https://blood-lang.org). It reads, renders, creates, edits,
encrypts and signs PDF files. PDFBox and PDFium were the reference for what it should do.

There are no foreign functions. Decompression, image codecs, fonts, ciphers, signatures and
the renderer are all Blood code, on top of the `std` that comes with the compiler. The
package asks for no capabilities: it works on bytes and never touches files or the network.

[FEATURES.md](FEATURES.md) lists what is done, what is partial and what is missing.

## Use

Tested with Blood 0.0.22. In your package's folder, run:

```
blood pkg add github:farookmohammed/blood-pdf@v0.2.0 --path bloodpdf
```

```blood
// Read
let d = bloodpdf.open(bytes)?                       // open_with(bytes, "secret") for a password
let page = d.page(0)?
let words = d.page_text(page, bloodpdf.TextOptions {})
let png = bloodpdf.encode_png(d.render(page, bloodpdf.RenderOptions { dpi: 150.0 })?, 150.0)

// Print: to a file, or as the body of a message to a printer (see ipp.blood)
let two_up = bloodpdf.PrintOptions { columns: 2, sides: .LongEdge, paper: .Some(bloodpdf.A4) }
let ps = d.print(two_up, .PostScript)?              // or .Pdf, or .PwgRaster

// Change
d.set_field("person.name", ["Ann"])?
d.set_rotation(page, 90)
let updated = d.save_incremental()?                 // or d.save(bloodpdf.SaveOptions {})?

// Check for PDF/A
let report = bloodpdf.check_pdfa(bytes, .Some(.A2b))?  // .None takes the level the file names
if !report.conforms() { for p in report.problems { log(p.rule, p.place, p.message) } }

// Convert to PDF/A
let pdfa = d.to_pdfa(bloodpdf.PdfaOptions { level: .A2b })?
if pdfa.report.conforms() { write(pdfa.data) }      // pdfa.changes says what is different

// Create
let n = bloodpdf.Doc.new()
let p = n.add_page(595.0, 842.0)
let f = n.standard_font("Helvetica")?               // or embed_font(ttf_bytes), then finish_font
let c = bloodpdf.Canvas.new()
c.text(mut f, 24.0, 72.0, 760.0, "Hello")
n.draw(p, c, false)
let file = n.save(bloodpdf.SaveOptions {})?
```

An embedded font writes any script it has glyphs for: Arabic is joined, Indic syllables are
formed, and mixed directions are put in order. The direction, language and font features can be set:

```blood
let u = n.embed_font(urdu_ttf)?
u.direction = .RightToLeft                          // .Auto goes by the text
u.set_language("ur")
u.set_features("-liga +ss01")
let rest = c.text_box(mut u, 14.0, area, text, .Right, 1.6)   // returns what didn't fit
n.finish_font(u)?                                   // once all text is drawn
```

`embed_font` takes TrueType, OpenType and Type 1 fonts; `embed_type1` also takes the AFM file.

Rendering can be done in steps, so that a program can show what is there so far, do other work
or give up:

```blood
let job = d.start_render(page, bloodpdf.RenderOptions { dpi: 150.0 })?
while !job.step(d, 500) {                           // up to 500 units of work at a time
    show(job.image(), job.progress())
}
```

Images can be added as JPEG 2000 with `add_raster_jpx`, and black and white pages as JBIG2 with
`add_bitmaps_jbig2`, which stores letters that repeat only once for all the pages.

Encrypting needs unpredictable bytes. The library has no random source of its own, so pass 32
of them in `EncryptOptions.entropy`, for example from `std.sys.Random`.

Files can also be encrypted to certificates, so that only the owners of the matching private
keys can open them:

```blood
let ann = bloodpdf.Recipient { cert: bloodpdf.read_certificates(ann_pem)?[0].clone(), owner: true }
let bob = bloodpdf.Recipient { cert: bloodpdf.read_certificates(bob_pem)?[0].clone(), permissions: bloodpdf.Permissions { print: false } }
let o = bloodpdf.CertEncryptOptions { recipients: [ann, bob], entropy: random_32_bytes }
let locked = d.save(bloodpdf.SaveOptions { encrypt_to: .Some(o) })?

let e = bloodpdf.open_with_key(locked, bloodpdf.Signer.read([bob_p12], "password of the key file")?)?
```

`mac: true` in either kind of options adds an integrity code. A file whose code is wrong fails to
open with `.Tampered`; `open_with_options` with `ignore_integrity: true` opens it anyway.

Signing, and deciding whether a signature can be trusted:

```blood
let signed = d.sign("Signature1", bloodpdf.Signer.read([ann_p12], "password")?, bloodpdf.SignInfo {})?

let f = bloodpdf.open(signed)?
let o = bloodpdf.TrustOptions { roots: bloodpdf.read_certificates(root_pem)?, now: bloodpdf.Date { year: 2026, month: 3 } }
for s in f.signatures() {
    let r = f.check_trust(s, o)
    // r.valid, r.problems, r.stamps, r.report
}
```

Scripts and XFA forms need a `Session`, which holds the open document. It runs the scripts that
belong to what you do, and lists what they ask for:

```blood
let s = bloodpdf.Session.new(d, bloodpdf.SessionOptions { now: ms_since_1970, answers: ["Ann"] })
s.open()                                            // the scripts of opening
s.fill("order.count", ["3"])?                       // checks, formats and calculates
s.press("order.send", 0)?                           // or mouse_down, typing, key …
let total = s.value("order.total")
for e in s.events() { log(e.show()) }               // alerts, mails, printing, console …
s.wait(1000.0)                                      // lets timers run
let filled = s.close().save(bloodpdf.SaveOptions {})?
```

`s.flatten()` turns the form into plain pages, which can then be rendered or read like any others.
Opening a document without a `Session` never runs a script.

Barcodes go on a page or into a picture:

```blood
let b = bloodpdf.make_barcode(.Qr, "https://example.com", bloodpdf.BarcodeOptions {})?
c.barcode(b, 72.0, 600.0, 90.0, 90.0)               // or b.picture(4, 120)
```

The library knows neither the time nor the network. Pass the current date in `now`, and
certificate revocation lists and OCSP answers in `crls` and `ocsps`. `ocsp_request` and
`timestamp_request` write what to send to a certificate's issuer or a time stamp authority.

## Command line

`cli` is a program built on the library. It has commands for most of what the library does.

```
cd cli
blood build --release -o bpdf
./bpdf                                  # lists the commands
./bpdf text in.pdf
./bpdf render in.pdf page 150
./bpdf merge out.pdf a.pdf b.pdf
./bpdf fromimages scan.pdf 1.png 2.png jbig2   # black and white pages, small
./bpdf encryptto in.pdf out.pdf ann.pem bob.pem
./bpdf text out.pdf key=bob.p12 keypass=SECRET
./bpdf sign in.pdf out.pdf ann.p12 keypass=SECRET tsa=http://tsa.example/
./bpdf signatures out.pdf roots=roots.pem online=yes
./bpdf validate in.pdf 2b               # PDF/A; the level is optional
./bpdf topdfa in.pdf out.pdf 2b         # fonts for text without one may follow
./bpdf script in.pdf out.pdf order.count=3 press=order.send flatten
./bpdf xfa in.pdf form.xdp              # the XFA form as XML
./bpdf barcode code.png qr "some text"  # or a .pdf
./bpdf print in.pdf out.ps nup=2x2 paper=a4
./bpdf print in.pdf ipp://printer.local/ipp/print pages=1-4 sides=long
./bpdf printer ipp://printer.local/ipp/print
```

## Tests

```
blood test
```

The tests need nothing but the compiler. They check the code against published vectors and
against files made by other programs (libjpeg, OpenJPEG, OpenJPH, libtiff, jbig2enc, Brotli,
ReportLab, qpdf, PDFium, pyHanko, PDFBox, OpenSSL, Little CMS, Pillow, Node.js, zxing-cpp), which are stored in the
`*_fixtures.blood` files of `bloodpdf/src/data`. The certificate chain tests are NIST's (PKITS).
The PDF/A tests use files of the veraPDF corpus, in
`pdfa_fixtures.blood`.

GitHub Actions runs them on Linux (x86-64 and Arm) and macOS (Arm) for every push and pull
request, then builds the command line and tries it on a few files.

## Releases

Set the same `version` in `bloodpdf/package.blood` and `cli/package.blood`, then push a tag that
matches it, such as `v0.1.0`, or publish a release with that tag on GitHub's release page. If every
build passes, the workflow adds the command line for each platform, the source and checksums to the
release, and creates the release first if there is none.

## Layout

| Files in `bloodpdf/src` | What they do |
| --- | --- |
| `obj` `lexer` `open` `mend` `save` `filters` `textstring` | Objects, parsing, repair, writing |
| `cipher` `cipher_old` `crypt` `pubsec` `mac` | Encryption, integrity codes |
| `der` `secretnum` `keyfile` `cms` `sign` | Certificates, private keys, signatures |
| `trust` `revocation` `proof` | Certificate chains, CRLs and OCSP, time stamps, stored validation data |
| `page` `merge` | Page tree, import, split, overlay, merge |
| `encoding` `cmap` `ttf` `cff` `cff_subset` `cff_write` `font` `outfont` `outtype1` `outlines` | Fonts, for reading and for writing, and built-in outlines |
| `unidata` `uax9` `linebreak` `otl` `shape` `shape_indic` `layout` | Laying out new text: character properties, direction, line breaks, shaping |
| `text` `bidi` | Text extraction and search |
| `jpeg` `jpeg_arith` `jpx` `jpx_ht` `jpx_enc` `jbig2` `jbig2_enc` `mq` `ccitt` `png` `raster` `image` | Images |
| `brotli` | The Brotli filter |
| `path` `function` `color` `icc` `content` `interp` `scan` `shading` `render` `progress` | Content streams and rendering |
| `canvas` `annot` `annot_draw` `forms` `nav` `docinfo` `xml` | Drawing, annotations, forms, bookmarks, metadata |
| `print` `postscript` `pwg` `ipp` | Printing |
| `session` | Documents with scripts and XFA forms, in use |
| `js/*` | The JavaScript engine, and the objects that PDF scripts use |
| `xfa/*` | XFA forms: the template and data, paths, FormCalc, picture clauses, layout, drawing |
| `barcode` `picturefile` | Barcodes; BMP, GIF and TIFF files |
| `pdfa` `pdfa_file` `pdfa_doc` `pdfa_page` `pdfa_font` `pdfa_xmp` `xmp_model` | PDF/A validation |
| `to_pdfa` `to_pdfa_doc` `to_pdfa_page` `to_pdfa_font` `to_pdfa_xmp` `cff_write` `icc_make` | PDF/A conversion |
| `*_tests` | Tests |

The `tools/gen_*.py` scripts rebuild the tables in `src/data`. Their sources
and licenses are in [THIRD-PARTY.md](THIRD-PARTY.md).

## License

[MIT](LICENSE). The bundled font and character data keeps its own licenses, listed in
[THIRD-PARTY.md](THIRD-PARTY.md).
