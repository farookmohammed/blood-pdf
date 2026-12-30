#!/usr/bin/env bash
# Runs the built command line on files it makes itself.
# usage: smoke.sh PATH_TO_BPDF     (also checks the files with qpdf when it is installed)
set -euo pipefail

bpdf=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cd "$work"

die() { echo "smoke: $*" >&2; exit 1; }
has() { grep -qF -- "$2" "$1" || die "'$2' is missing from $1"; }

"$bpdf" formdemo form.pdf
"$bpdf" info form.pdf > info.txt
has info.txt "pages 2"

"$bpdf" fill form.pdf filled.pdf "person.name=Ann Example"
"$bpdf" fields filled.pdf > fields.txt
has fields.txt "Ann Example"

"$bpdf" merge merged.pdf form.pdf filled.pdf
"$bpdf" info merged.pdf > merged.txt
has merged.txt "pages 4"

"$bpdf" text form.pdf > plain.txt
[ -s plain.txt ] || die "no text came out of form.pdf"
"$bpdf" encrypt form.pdf locked.pdf user owner aes256
"$bpdf" text locked.pdf pass=user > unlocked.txt
cmp plain.txt unlocked.txt || die "encryption changed the text"
if "$bpdf" text locked.pdf > /dev/null 2>&1; then die "locked.pdf opened without its password"; fi

"$bpdf" render form.pdf page 72
for n in 1 2; do
  [ "$(head -c 4 "page-$n.png" | tail -c 3)" = PNG ] || die "page-$n.png is not a PNG"
done

"$bpdf" encrypt form.pdf sealed.pdf user owner aes256 mac=yes
"$bpdf" info sealed.pdf pass=user > sealed.txt
has sealed.txt "integrity code right"
echo >> sealed.pdf
if "$bpdf" info sealed.pdf pass=user > /dev/null 2>&1; then die "a changed file opened in spite of its integrity code"; fi

if command -v openssl > /dev/null; then
  openssl req -x509 -newkey rsa:2048 -nodes -keyout key.pem -out cert.pem -days 30 -subj "/CN=Smoke test" 2> /dev/null
  openssl pkcs12 -export -inkey key.pem -in cert.pem -out key.p12 -passout pass:secret
  "$bpdf" sign form.pdf signed.pdf key.p12 keypass=secret
  "$bpdf" signatures signed.pdf roots=cert.pem > signatures.txt
  has signatures.txt "  trusted yes"
fi

"$bpdf" print form.pdf sheet.pdf nup=2x1 paper=a4
"$bpdf" info sheet.pdf > sheet.txt
has sheet.txt "pages 1"
"$bpdf" print form.pdf sheet.ps booklet
has sheet.ps "%%Pages: 2"
"$bpdf" print form.pdf sheet.pwg dpi=72 gray
[ "$(head -c 13 sheet.pwg)" = RaS2PwgRaster ] || die "sheet.pwg is not printer raster"

cat > scripted.pdf << 'EOF'
%PDF-1.7
1 0 obj
<</Type/Catalog/Pages 2 0 R/AcroForm<</Fields[4 0 R 5 0 R]/CO[5 0 R]/DA(/Helv 10 Tf 0 g)/DR<</Font<</Helv 6 0 R>>>>>>/OpenAction<</S/JavaScript/JS(app.alert\("open "+this.numPages\))>>>>
endobj
2 0 obj
<</Type/Pages/Kids[3 0 R]/Count 1>>
endobj
3 0 obj
<</Type/Page/Parent 2 0 R/MediaBox[0 0 200 200]/Annots[4 0 R 5 0 R]>>
endobj
4 0 obj
<</Type/Annot/Subtype/Widget/FT/Tx/T(price)/Rect[20 150 180 170]/F 4>>
endobj
5 0 obj
<</Type/Annot/Subtype/Widget/FT/Tx/T(total)/Rect[20 100 180 120]/F 4/AA<</C<</S/JavaScript/JS(event.value=this.getField\("price"\).value*2)>>/F<</S/JavaScript/JS(AFNumber_Format\(2,0,0,0,"",true\))>>>>>>
endobj
6 0 obj
<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>
endobj
trailer
<</Root 1 0 R>>
EOF
"$bpdf" script scripted.pdf added.pdf price=1200 "run=app.viewerType" flatten > events.txt
has events.txt "Alert: open 1"
"$bpdf" text added.pdf > added.txt
has added.txt "2,400.00"

cat > dynamic.pdf << 'EOF'
%PDF-1.7
1 0 obj
<</Type/Catalog/Pages 2 0 R/NeedsRendering true/AcroForm<</Fields[]/XFA 4 0 R>>>>
endobj
2 0 obj
<</Type/Pages/Kids[3 0 R]/Count 1>>
endobj
3 0 obj
<</Type/Page/Parent 2 0 R/MediaBox[0 0 200 200]>>
endobj
4 0 obj
<</Length 506>>
stream
<xdp:xdp xmlns:xdp="http://ns.adobe.com/xdp/"><template xmlns="http://www.xfa.org/schema/xfa-template/2.8/"><subform name="form" layout="tb"><pageSet><pageArea><contentArea w="4in" h="4in"/><medium short="5in" long="5in"/></pageArea></pageSet><field name="n" w="2in" h="0.3in"><ui><numericEdit/></ui></field><field name="twice" w="2in" h="0.3in"><ui><textEdit/></ui><calculate><script contentType="application/x-formcalc">Concat("Twice: ", n * 2)</script></calculate></field></subform></template></xdp:xdp>
endstream
endobj
trailer
<</Root 1 0 R>>
EOF
"$bpdf" script dynamic.pdf laid.pdf form.n=21 flatten > /dev/null
"$bpdf" text laid.pdf > laid.txt
has laid.txt "Twice: 42"
"$bpdf" xfa dynamic.pdf form.xdp
has form.xdp "x-formcalc"

"$bpdf" barcode code.png qr "smoke test"
[ "$(head -c 4 code.png | tail -c 3)" = PNG ] || die "code.png is not a PNG"
"$bpdf" barcode code.pdf pdf417 "smoke test"

if command -v qpdf > /dev/null; then
  for f in form filled merged sheet added laid code; do qpdf --check "$f.pdf"; done
  qpdf --password=user --check locked.pdf
fi
echo "smoke: ok"
