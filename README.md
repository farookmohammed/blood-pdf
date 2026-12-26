# bloodpdf

A PDF library written in [Blood](https://blood-lang.org). It reads, renders, creates, edits,
encrypts and signs PDF files. PDFBox and PDFium were the reference for what it should do.

There are no foreign functions. Decompression, image codecs, fonts, ciphers, signatures and
the renderer are all Blood code, on top of the `std` that comes with the compiler. The
package asks for no capabilities: it works on bytes and never touches files or the network.

[FEATURES.md](FEATURES.md) lists what is done, what is partial and what is missing.

## Use

Tested with Blood 0.0.22. Put the `bloodpdf` directory in your workspace and add
`deps: [Dep { name: "bloodpdf" }]` to your `package.blood`.

```blood
// Read
let d = bloodpdf.open(bytes)?                       // open_with(bytes, "secret") for a password
let page = d.page(0)?
let words = d.page_text(page, bloodpdf.TextOptions {})
let png = bloodpdf.encode_png(d.render(page, bloodpdf.RenderOptions { dpi: 150.0 })?, 150.0)

// Change
d.set_field("person.name", ["Ann"])?
d.set_rotation(page, 90)
let updated = d.save_incremental()?                 // or d.save(bloodpdf.SaveOptions {})?

// Check for PDF/A
let report = bloodpdf.check_pdfa(bytes, .Some(.A2b))?  // .None takes the level the file names
if !report.conforms() { for p in report.problems { /* p.rule, p.place, p.message */ } }

// Create
let n = bloodpdf.Doc.new()
let p = n.add_page(595.0, 842.0)
let f = n.standard_font("Helvetica")?               // or embed_font(ttf_bytes), then finish_font
let c = bloodpdf.Canvas.new()
c.text(mut f, 24.0, 72.0, 760.0, "Hello")
n.draw(p, c, false)
let file = n.save(bloodpdf.SaveOptions {})?
```

Encrypting needs unpredictable bytes. The library has no random source of its own, so pass 32
of them in `EncryptOptions.entropy`, for example from `std.sys.Random`.

## Command line

`cli` is a program built on the library. It has commands for most of what the library does.

```
cd cli
blood build --release -o bpdf
./bpdf                                  # lists the commands
./bpdf text in.pdf
./bpdf render in.pdf page 150
./bpdf merge out.pdf a.pdf b.pdf
./bpdf validate in.pdf 2b               # PDF/A; the level is optional
```

## Tests

```
blood test
```

The tests need nothing but the compiler. They check the code against published vectors and
against files made by other programs (libjpeg, OpenJPEG, libtiff, jbig2enc, ReportLab, qpdf,
PDFium, pyHanko), which are stored in `bloodpdf/src/data/fixtures.blood`.
The PDF/A tests use files of the veraPDF corpus, in `pdfa_fixtures.blood`.

## Layout

| Files in `bloodpdf/src` | What they do |
| --- | --- |
| `obj` `lexer` `open` `save` `filters` `textstring` | Objects, parsing, repair, writing |
| `cipher` `crypt` `der` `sign` | Encryption, certificates, signatures |
| `page` `merge` | Page tree, import, split, overlay, merge |
| `encoding` `cmap` `ttf` `cff` `font` `outfont` | Fonts, for reading and for writing |
| `text` `bidi` | Text extraction and search |
| `jpeg` `jpx` `jbig2` `mq` `ccitt` `png` `raster` `image` | Images |
| `path` `function` `color` `content` `interp` `scan` `shading` `render` | Content streams and rendering |
| `canvas` `annot` `annot_draw` `forms` `nav` `docinfo` `xml` | Drawing, annotations, forms, bookmarks, metadata |
| `pdfa` `pdfa_file` `pdfa_doc` `pdfa_page` `pdfa_font` `pdfa_xmp` `xmp_model` | PDF/A validation |
| `*_tests` | Tests |

`tools/gen_data.py`, `tools/gen_fixtures.py` and `tools/gen_pdfa_fixtures.py` rebuild the tables in `src/data`. Their sources
and licenses are in [THIRD-PARTY.md](THIRD-PARTY.md).

## License

[MIT](LICENSE). The bundled font and character data keeps its own licenses, listed in
[THIRD-PARTY.md](THIRD-PARTY.md).
