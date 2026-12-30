"""Writes bloodpdf/src/xfa/locale_data.blood: names, patterns and symbols of the languages
XFA forms are shown in. The data is PDFium's (BSD licence, see THIRD-PARTY.md).

    python3 tools/gen_xfa_locales.py PDFIUM_CHECKOUT
"""
import os
import re
import sys
import xml.etree.ElementTree as ET
import zlib

src = open(os.path.join(sys.argv[1], 'xfa/fxfa/parser/cxfa_localemgr.cpp'), encoding='utf-8').read()
lines = []
for m in re.finditer(r'k_\w+_Loa?c\w+\[\] = \{([^}]*)\}', src):
    x = ET.fromstring(zlib.decompress(bytes(int(h, 16) for h in re.findall(r'0x[0-9A-F]+', m[1]))))
    def names(tag):
        rows = x.findall('calendarSymbols/' + tag)
        full = next(r for r in rows if r.get('abbr') != '1')
        short = next((r for r in rows if r.get('abbr') == '1'), full)
        return [[c.text or '' for c in r] for r in (full, short)]
    def named(path, keys):
        have = {c.get('name'): c.text or '' for c in x.findall(path)}
        return [have.get(k, '') for k in keys]
    mf, ms = names('monthNames')
    df, ds = names('dayNames')
    lists = [mf, ms, df, ds, names('meridiemNames')[0], names('eraNames')[0],
             named('datePatterns/datePattern', ['full', 'long', 'med', 'short']),
             named('timePatterns/timePattern', ['full', 'long', 'med', 'short']),
             named('numberPatterns/numberPattern', ['numeric', 'currency', 'percent']),
             named('numberSymbols/numberSymbol', ['decimal', 'grouping', 'percent', 'minus']),
             named('currencySymbols/currencySymbol', ['symbol', 'isoname'])]
    assert not any(';' in s or '\t' in s or '\n' in s for l in lists for s in l)
    lines.append('\t'.join([x.get('name')] + [';'.join(l) for l in lists]))
text = '\n'.join(lines).replace('\\', '\\\\').replace('"', '\\"').replace('$', '$$').replace('\t', '\\t').replace('\n', '\\n')
with open('bloodpdf/src/xfa/locale_data.blood', 'w', encoding='utf-8') as f:
    f.write('/// Made by tools/gen_xfa_locales.py from PDFium. Do not edit.\nnamespace bloodpdf.xfa\n\nconst LOCALES: str = "%s"\n' % text)
print(len(lines), 'languages')
