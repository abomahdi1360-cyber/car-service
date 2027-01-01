#!/usr/bin/env python3
"""Post-fix the machine-translated Persian page source.

Usage: python3 postfix.py INPUT.fa.salam [OUTPUT]
The `salam translate fa` + `salam check --fix` output needs a few corrections
for the page-language values the auto-fixer does not map correctly.
"""
import re, sys

src = sys.argv[1]
dst = sys.argv[2] if len(sys.argv) > 2 else src
s = open(src, encoding='utf-8').read()

# 1) enum values written with Persian guillemets by --fix -> double quotes,
#    only on lines that hold no string literal (guillemets inside prose stay).
lines = []
for line in s.split('\n'):
    if '«' in line and '"' not in line:
        line = re.sub(r'«([^»]*)»', r'"\1"', line)
    lines.append(line)
s = '\n'.join(lines)

# 2) pointer cursor keyword
s = s.replace('نشانگر = "اشاره\u200cگر"', 'نشانگر = "اشاره"')

# 3) grid track functions keep their language-neutral names
s = re.sub(r'تکرار\(فیلل، مینماکس\((\d+px)، 1fr\)\)', r'repeat(fill, minmax(\1, 1fr))', s)

# 4) gradient function name
s = re.sub(r'لینیار\(', 'linear(', s)

# 5) `align` values accepted by the compiler
s = s.replace('تراز = "پایان"', 'تراز = "انتها"')
s = re.sub(r'^[ \t]*تراز = "آغاز"\n', '', s, flags=re.M)

# 6) enum member names the machine translation rewrites for LOCATION_STATE:
#    Ready is translated as the page keyword ("آماده است") instead of the member.
s = s.replace('دستگاه.وضعیت مکان.آماده است', 'دستگاه.وضعیت مکان.آماده')

# 7) `js` package: translate leaves `import js` but rewrites js.X to جس.X
s = s.replace('واردسازی js', 'واردسازی جاوااسکریپت')
s = s.replace('جس.', 'جاوااسکریپت.')

# 8) SALAM_JS macro must stay in English (not سلام جاوااسکریپت)
s = s.replace('اگر سلام جاوااسکریپت:', 'اگر SALAM_JS:')
s = s.replace('تعریف\u200cشده(SALAM_JS)', 'تعریف\u200cشده(سلام جاوااسکریپت)')

open(dst, 'w', encoding='utf-8').write(s)
print('postfix applied ->', dst)
