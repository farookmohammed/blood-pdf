# Third-party data

The code in this repository is written in Blood and uses only Blood's standard library. The
tables in `bloodpdf/src/data` were made by `tools/gen_data.py` and `tools/gen_codec_data.py` from the sources below, and they
end up in every program that uses the package. Keep these notices when you distribute it.

| Data | Source | License |
| --- | --- | --- |
| Substitute outlines for the standard 14 fonts (`fonts.blood`) | Foxit fonts in PDFium | BSD-3-Clause, below |
| Font metrics (`metrics.blood`) | Adobe Core 14 AFM files | Adobe's AFM notice, below |
| Predefined CMaps (`cmaps.blood`) | Adobe CMap resources, as shipped in PDFBox | BSD-3-Clause, below |
| Glyph names (`glyphs.blood`) | Adobe Glyph List, as shipped in PDFBox | Adobe's notice, below |
| Encoding vectors (`encodings.blood`) | fontTools tables; the MacExpert names from PDFium | MIT; BSD-3-Clause, below |
| Outlines of Chinese, Japanese and Korean characters (`outlines.blood`) | Droid Sans Fallback, from Android. Digitized data copyright Google Corporation © 2006. Converted to another format, with parts left out | Apache-2.0, https://www.apache.org/licenses/LICENSE-2.0 |
| Outlines of other scripts (`outlines.blood`) | Arimo, Tinos and Noto fonts, converted to another format, with parts left out | SIL Open Font License 1.1, below |
| Character properties (`unicode.blood`) | Unicode Character Database and HarfBuzz's shaping tables | Unicode License v3 and HarfBuzz's license, below |
| The rules of text shaping (`otl.blood`, `shape.blood`, `shape_indic.blood`) | Follow HarfBuzz | HarfBuzz's license, below |
| Presentation forms (`forms.blood`) | Unicode Character Database | Unicode License v3, https://www.unicode.org/license.txt |
| Brotli's dictionary, word transforms and context table (`brotli.blood`) | google/brotli | MIT, below |
| High-throughput JPEG 2000 code tables (`htj2k.blood`) | OpenJPH | BSD-2-Clause, below |
| XFA element and attribute tables (`xfa/schema_data.blood`) and locale data (`xfa/locale_data.blood`) | PDFium | BSD-3-Clause, below |
| PDF417 bar patterns (`barcode_data.blood`) | ISO/IEC 15438, as listed in PDFium's copy of ZXing and Barcode4J | Apache-2.0, https://www.apache.org/licenses/LICENSE-2.0 |
| Normalization tables of JavaScript strings (`js/normal.blood`) | Unicode Character Database | Unicode License v3, below |
| CMYK conversion coefficients (`color.blood`) | pdf.js, Mozilla Foundation | Apache-2.0, https://www.apache.org/licenses/LICENSE-2.0 |

`pdfa_fixtures.blood`, used only by the tests, holds unchanged files of the
[veraPDF corpus](https://github.com/veraPDF/veraPDF-corpus) by the veraPDF consortium, under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The PDF/A rule numbers follow veraPDF's
[validation profiles](https://github.com/veraPDF/veraPDF-validation-profiles), also CC BY 4.0. No
veraPDF code is used.

`pkits_fixtures.blood`, used only by the tests, holds certificates and revocation lists of NIST's
[Public Key Interoperability Test Suite](https://csrc.nist.gov/projects/pki-testing), which is in
the public domain, as copied in BoringSSL.

`fixtures.blood` holds files made for the tests by `tools/gen_fixtures.py`. The fonts in it were
drawn for this purpose, and its private keys are throwaway test keys.

`codec_fixtures.blood`, also only for the tests, holds files made by `tools/gen_codec_fixtures.py`
and one, `simple_dec_irv97_64x64_yuv.jph`, from
[jp2k_test_codestreams](https://github.com/aous72/jp2k_test_codestreams), copyright 2022 Aous Naman,
under the same BSD-2-Clause terms as OpenJPH below.

`js/calc_cases_tests.blood` and `xfa/picture_tests.blood`, also only for the tests, hold cases from
PDFium's own tests, under the BSD-3-Clause license below.

`text_fixtures.blood`, also only for the tests, holds parts of twelve Noto fonts (Sans, Naskh Arabic,
and Sans for Hebrew, Devanagari, Bengali, Tamil, Khmer, Myanmar, Thai, Sinhala, Balinese and Syriac)
under the SIL Open Font License below, lines from the Unicode Character Database's test files, and a
Type 1 font drawn for this purpose.

## PDFium

```
Copyright 2014 The PDFium Authors

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are
met:

   * Redistributions of source code must retain the above copyright
notice, this list of conditions and the following disclaimer.
   * Redistributions in binary form must reproduce the above
copyright notice, this list of conditions and the following disclaimer
in the documentation and/or other materials provided with the
distribution.
   * Neither the name of Google Inc. nor the names of its
contributors may be used to endorse or promote products derived from
this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
"AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR
A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT
OWNER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL,
SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT
LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE,
DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY
THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
(INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
```

## Adobe data (from the PDFBox license file)

```
Adobe Font Metrics (AFM) for PDF Core 14 Fonts

   This file and the 14 PostScript(R) AFM files it accompanies may be used,
   copied, and distributed for any purpose and without charge, with or without
   modification, provided that all copyright notices are retained; that the
   AFM files are not distributed without this file; that all modifications
   to this file or any of the AFM files are prominently noted in the modified
   file(s); and that this paragraph is not modified. Adobe Systems has no
   responsibility or obligation to support the use of the AFM files. 

CMaps for PDF Fonts (http://opensource.adobe.com/wiki/display/cmap/Downloads)

   Copyright 1990-2009 Adobe Systems Incorporated.
   All rights reserved.

   Redistribution and use in source and binary forms, with or without
   modification, are permitted provided that the following conditions
   are met:

   Redistributions of source code must retain the above copyright notice,
   this list of conditions and the following disclaimer.

   Redistributions in binary form must reproduce the above copyright notice,
   this list of conditions and the following disclaimer in the documentation
   and/or other materials provided with the distribution. 

   Neither the name of Adobe Systems Incorporated nor the names of its
   contributors may be used to endorse or promote products derived from this
   software without specific prior written permission. 

   THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
   AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
   IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
   ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE
   LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR
   CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
   SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS
   INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN
   CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE)
   ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF
   THE POSSIBILITY OF SUCH DAMAGE.

Glyphlist (http://www.adobe.com/devnet/opentype/archives/glyph.html)

   Copyright (c) 1997,1998,2002,2007 Adobe Systems Incorporated
 
   Permission is hereby granted, free of charge, to any person obtaining a
   copy of this documentation file to use, copy, publish, distribute,
   sublicense, and/or sell copies of the documentation, and to permit
   others to do the same, provided that:
   - No modification, editing or other alteration of this document is
   allowed; and
   - The above copyright notice and this permission notice shall be
   included in all copies of the documentation.
 
   Permission is hereby granted, free of charge, to any person obtaining a
   copy of this documentation file, to create their own derivative works
   from the content of this document to use, copy, publish, distribute,
   sublicense, and/or sell the derivative works, and to permit others to do
   the same, provided that the derived work is not represented as being a
   copy or version of this document.
 
   Adobe shall not be liable to any party for any loss of revenue or profit
   or for indirect, incidental, special, consequential, or other similar
   damages, whether based on tort (including without limitation negligence
   or strict liability), contract or other legal or equitable grounds even
   if Adobe has been advised or had reason to know of the possibility of
   such damages. The Adobe materials are provided on an "AS IS" basis.
   Adobe specifically disclaims all express, statutory, or implied
   warranties relating to the Adobe materials, including but not limited to
   those concerning merchantability or fitness for a particular purpose or
   non-infringement of any third party rights regarding the Adobe
   materials.
```

## Brotli

```
Copyright (c) 2009, 2010, 2013-2016 by the Brotli Authors.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.  IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.
```

## OpenJPH

```
BSD 2-Clause License

Copyright (c) 2019, Aous Naman
Copyright (c) 2019, Kakadu Software Pty Ltd, Australia
Copyright (c) 2019, The University of New South Wales, Sydney, Australia
All rights reserved.

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are met:

1. Redistributions of source code must retain the above copyright notice, this
   list of conditions and the following disclaimer.

2. Redistributions in binary form must reproduce the above copyright notice,
   this list of conditions and the following disclaimer in the documentation
   and/or other materials provided with the distribution.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE
FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY,
OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
```

## HarfBuzz

```
HarfBuzz is licensed under the so-called "Old MIT" license.  Details follow.
For parts of HarfBuzz that are licensed under different licenses see individual
files named COPYING in subdirectories where applicable. The Unicode data used
to generate tables in HarfBuzz is covered by the notice in COPYING.unicode.

Copyright © 2010-2022  Google, Inc.
Copyright © 2015-2020  Ebrahim Byagowi
Copyright © 2019,2020  Facebook, Inc.
Copyright © 2012,2015  Mozilla Foundation
Copyright © 2011  Codethink Limited
Copyright © 2008,2010  Nokia Corporation and/or its subsidiary(-ies)
Copyright © 2009  Keith Stribley
Copyright © 2011  Martin Hosken and SIL International
Copyright © 2007  Chris Wilson
Copyright © 2005,2006,2020,2021,2022,2023  Behdad Esfahbod
Copyright © 2004,2007,2008,2009,2010,2013,2021,2022,2023  Red Hat, Inc.
Copyright © 1998-2005  David Turner and Werner Lemberg
Copyright © 2016  Igalia S.L.
Copyright © 2022  Matthias Clasen
Copyright © 2018,2021  Khaled Hosny
Copyright © 2018,2019,2020  Adobe, Inc
Copyright © 2013-2015  Alexei Podtelezhnikov

For full copyright notices consult the individual files in the package.


Permission is hereby granted, without written agreement and without
license or royalty fees, to use, copy, modify, and distribute this
software and its documentation for any purpose, provided that the
above copyright notice and the following two paragraphs appear in
all copies of this software.

IN NO EVENT SHALL THE COPYRIGHT HOLDER BE LIABLE TO ANY PARTY FOR
DIRECT, INDIRECT, SPECIAL, INCIDENTAL, OR CONSEQUENTIAL DAMAGES
ARISING OUT OF THE USE OF THIS SOFTWARE AND ITS DOCUMENTATION, EVEN
IF THE COPYRIGHT HOLDER HAS BEEN ADVISED OF THE POSSIBILITY OF SUCH
DAMAGE.

THE COPYRIGHT HOLDER SPECIFICALLY DISCLAIMS ANY WARRANTIES, INCLUDING,
BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND
FITNESS FOR A PARTICULAR PURPOSE.  THE SOFTWARE PROVIDED HEREUNDER IS
ON AN "AS IS" BASIS, AND THE COPYRIGHT HOLDER HAS NO OBLIGATION TO
PROVIDE MAINTENANCE, SUPPORT, UPDATES, ENHANCEMENTS, OR MODIFICATIONS.
```

## Unicode

```
UNICODE LICENSE V3

COPYRIGHT AND PERMISSION NOTICE

Copyright © 1991-2026 Unicode, Inc.

NOTICE TO USER: Carefully read the following legal agreement. BY
DOWNLOADING, INSTALLING, COPYING OR OTHERWISE USING DATA FILES, AND/OR
SOFTWARE, YOU UNEQUIVOCALLY ACCEPT, AND AGREE TO BE BOUND BY, ALL OF THE
TERMS AND CONDITIONS OF THIS AGREEMENT. IF YOU DO NOT AGREE, DO NOT
DOWNLOAD, INSTALL, COPY, DISTRIBUTE OR USE THE DATA FILES OR SOFTWARE.

Permission is hereby granted, free of charge, to any person obtaining a
copy of data files and any associated documentation (the "Data Files") or
software and any associated documentation (the "Software") to deal in the
Data Files or Software without restriction, including without limitation
the rights to use, copy, modify, merge, publish, distribute, and/or sell
copies of the Data Files or Software, and to permit persons to whom the
Data Files or Software are furnished to do so, provided that either (a)
this copyright and permission notice appear with all copies of the Data
Files or Software, or (b) this copyright and permission notice appear in
associated Documentation.

THE DATA FILES AND SOFTWARE ARE PROVIDED "AS IS", WITHOUT WARRANTY OF ANY
KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT OF
THIRD PARTY RIGHTS.

IN NO EVENT SHALL THE COPYRIGHT HOLDER OR HOLDERS INCLUDED IN THIS NOTICE
BE LIABLE FOR ANY CLAIM, OR ANY SPECIAL INDIRECT OR CONSEQUENTIAL DAMAGES,
OR ANY DAMAGES WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS,
WHETHER IN AN ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION,
ARISING OUT OF OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THE DATA
FILES OR SOFTWARE.

Except as contained in this notice, the name of a copyright holder shall
not be used in advertising or otherwise to promote the sale, use or other
dealings in these Data Files or Software without prior written
authorization of the copyright holder.
```

## Arimo, Tinos and Noto fonts

```
Copyright 2020 The Arimo Project Authors (https://github.com/googlefonts/arimo)
Copyright 2026 The Tinos Project Authors (https://github.com/googlefonts/tinos)
Copyright 2022 Google LLC. All Rights Reserved. (Noto Sans Math)
Copyright 2022 The Noto Project Authors (https://github.com/notofonts/arabic)
Copyright 2022 The Noto Project Authors (https://github.com/notofonts/armenian)
Copyright 2022 The Noto Project Authors (https://github.com/notofonts/balinese)
Copyright 2022 The Noto Project Authors (https://github.com/notofonts/canadian-aboriginal)
Copyright 2022 The Noto Project Authors (https://github.com/notofonts/cherokee)
Copyright 2022 The Noto Project Authors (https://github.com/notofonts/devanagari)
Copyright 2022 The Noto Project Authors (https://github.com/notofonts/ethiopic)
Copyright 2022 The Noto Project Authors (https://github.com/notofonts/georgian)
Copyright 2022 The Noto Project Authors (https://github.com/notofonts/gujarati)
Copyright 2022 The Noto Project Authors (https://github.com/notofonts/gurmukhi)
Copyright 2022 The Noto Project Authors (https://github.com/notofonts/kannada)
Copyright 2022 The Noto Project Authors (https://github.com/notofonts/khmer)
Copyright 2022 The Noto Project Authors (https://github.com/notofonts/lao)
Copyright 2022 The Noto Project Authors (https://github.com/notofonts/latin-greek-cyrillic)
Copyright 2022 The Noto Project Authors (https://github.com/notofonts/malayalam)
Copyright 2022 The Noto Project Authors (https://github.com/notofonts/myanmar)
Copyright 2022 The Noto Project Authors (https://github.com/notofonts/oriya)
Copyright 2022 The Noto Project Authors (https://github.com/notofonts/sinhala)
Copyright 2022 The Noto Project Authors (https://github.com/notofonts/symbols)
Copyright 2022 The Noto Project Authors (https://github.com/notofonts/syriac)
Copyright 2022 The Noto Project Authors (https://github.com/notofonts/tamil)
Copyright 2022 The Noto Project Authors (https://github.com/notofonts/telugu)
Copyright 2022 The Noto Project Authors (https://github.com/notofonts/thaana)
Copyright 2022 The Noto Project Authors (https://github.com/notofonts/thai)
Copyright 2022 The Noto Project Authors (https://github.com/notofonts/tibetan)
Copyright 2023 The Noto Project Authors (https://github.com/notofonts/mongolian)
Copyright 2024 The Noto Project Authors (https://github.com/notofonts/hebrew)
Copyright 2025 The Noto Project Authors (https://github.com/notofonts/bengali)

This Font Software is licensed under the SIL Open Font License, Version 1.1.

-----------------------------------------------------------
SIL OPEN FONT LICENSE Version 1.1 - 26 February 2007
-----------------------------------------------------------

PREAMBLE
The goals of the Open Font License (OFL) are to stimulate worldwide
development of collaborative font projects, to support the font creation
efforts of academic and linguistic communities, and to provide a free and
open framework in which fonts may be shared and improved in partnership
with others.

The OFL allows the licensed fonts to be used, studied, modified and
redistributed freely as long as they are not sold by themselves. The
fonts, including any derivative works, can be bundled, embedded, 
redistributed and/or sold with any software provided that any reserved
names are not used by derivative works. The fonts and derivatives,
however, cannot be released under any other type of license. The
requirement for fonts to remain under this license does not apply
to any document created using the fonts or their derivatives.

DEFINITIONS
"Font Software" refers to the set of files released by the Copyright
Holder(s) under this license and clearly marked as such. This may
include source files, build scripts and documentation.

"Reserved Font Name" refers to any names specified as such after the
copyright statement(s).

"Original Version" refers to the collection of Font Software components as
distributed by the Copyright Holder(s).

"Modified Version" refers to any derivative made by adding to, deleting,
or substituting -- in part or in whole -- any of the components of the
Original Version, by changing formats or by porting the Font Software to a
new environment.

"Author" refers to any designer, engineer, programmer, technical
writer or other person who contributed to the Font Software.

PERMISSION & CONDITIONS
Permission is hereby granted, free of charge, to any person obtaining
a copy of the Font Software, to use, study, copy, merge, embed, modify,
redistribute, and sell modified and unmodified copies of the Font
Software, subject to the following conditions:

1) Neither the Font Software nor any of its individual components,
in Original or Modified Versions, may be sold by itself.

2) Original or Modified Versions of the Font Software may be bundled,
redistributed and/or sold with any software, provided that each copy
contains the above copyright notice and this license. These can be
included either as stand-alone text files, human-readable headers or
in the appropriate machine-readable metadata fields within text or
binary files as long as those fields can be easily viewed by the user.

3) No Modified Version of the Font Software may use the Reserved Font
Name(s) unless explicit written permission is granted by the corresponding
Copyright Holder. This restriction only applies to the primary font name as
presented to the users.

4) The name(s) of the Copyright Holder(s) or the Author(s) of the Font
Software shall not be used to promote, endorse or advertise any
Modified Version, except to acknowledge the contribution(s) of the
Copyright Holder(s) and the Author(s) or with their explicit written
permission.

5) The Font Software, modified or unmodified, in part or in whole,
must be distributed entirely under this license, and must not be
distributed under any other license. The requirement for fonts to
remain under this license does not apply to any document created
using the Font Software.

TERMINATION
This license becomes null and void if any of the above conditions are
not met.

DISCLAIMER
THE FONT SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO ANY WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT
OF COPYRIGHT, PATENT, TRADEMARK, OR OTHER RIGHT. IN NO EVENT SHALL THE
COPYRIGHT HOLDER BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY,
INCLUDING ANY GENERAL, SPECIAL, INDIRECT, INCIDENTAL, OR CONSEQUENTIAL
DAMAGES, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
FROM, OUT OF THE USE OR INABILITY TO USE THE FONT SOFTWARE OR FROM
OTHER DEALINGS IN THE FONT SOFTWARE.
```
