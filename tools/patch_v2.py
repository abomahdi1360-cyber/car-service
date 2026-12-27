# -*- coding: utf-8 -*-
"""APK feedback fixes on main.en.salam:
   1. data file under HOME on Android/iOS (SavedState is wiped on a cold start)
   2. service icons that render on the native Android UI (Font Awesome glyphs, emoji on the web)
   3. full icon picker, custom icon input only on the web
   4. cheaper painting: no shadows, flat hero background
   5. every typed field wrapped in a <label for=...> (tap caption or field -> focus + keyboard)
"""
import sys
p = 'main.en.salam'
src = open(p, encoding='utf-8').read()
L = src.split('\n')

def nz(t):
    return t.replace('\u200c', '')

def find(pred, count=1):
    hits = [i for i, l in enumerate(L) if pred(i, l)]
    assert len(hits) == count, (len(hits), hits[:8])
    return hits[0]

if any('انبارمسیر' in l for l in L):
    sys.exit('already patched')

FA = 'Font Awesome 6 Free'
FONTLINE = 'font = "%s", "Vazirmatn", "Tahoma", "sans"' % FA

# ---------------------------------------------------------------- 1) storage file
im = find(lambda i, l: nz(l).strip() == 'import gui.window')
L[im] = 'import os'

s0 = find(lambda i, l: nz(l).strip().startswith('// ---------- انبار داده'))
s1 = find(lambda i, l: l.startswith('func ') and '(): str:' in l and 'بارگذارینام' in nz(l))
storage = '''// ---------- انبار داده: وب localStorage؛ اندروید/بومی پرونده‌ای در HOME ----------
func انبارشماره(کلید: str): int:
    if کلید == "carapp.name":
        ret 0
    end
    if کلید == "carapp.km":
        ret 1
    end
    if کلید == "carapp.services":
        ret 2
    end
    if کلید == "carapp.logs":
        ret 3
    end
    ret 0
end

@leak "مسیر پروندهٔ داده تا پایان اجرا می‌ماند"
func انبارمسیر(): str:
    خ := os.Env("HOME")
    if خ.Len() == 0:
        ret "carapp.dat"
    end
    ret خ + "/carapp.dat"
end

@leak "دادهٔ ذخیره‌شده تا پایان اجرا می‌ماند"
func انبارخوان(کلید: str): str:
    if SALAM_UI_WEB:
        ret dom.StoreGetStr(کلید)
    end
    خام := os.ReadFile(انبارمسیر())
    if خام.Len() == 0:
        ret ""
    end
    بخش‌ها := str.Split(خام, "\\n␞\\n")
    شماره := انبارشماره(کلید)
    if شماره >= 0 and شماره < بخش‌ها.Len():
        ret بخش‌ها.Get(شماره)
    end
    ret ""
end

@leak "دادهٔ ذخیره‌شده تا پایان اجرا می‌ماند"
func انبارنویس(کلید: str, مقدار: str):
    if SALAM_UI_WEB:
        dom.StoreSetStr(کلید, مقدار)
        ret
    end
    خام := os.ReadFile(انبارمسیر())
    mut بخش‌ها := Vector {} as Vector<str>
    if خام.Len() > 0:
        بخش‌ها = str.Split(خام, "\\n␞\\n")
    end
    mut نو := Vector {} as Vector<str>
    repeat 4 in ن:
        if ن < بخش‌ها.Len():
            نو.Push(بخش‌ها.Get(ن))
        else:
            نو.Push("")
        end
    end
    نو.Set(انبارشماره(کلید), مقدار)
    متن := نو.Get(0) + "\\n␞\\n" + نو.Get(1) + "\\n␞\\n" + نو.Get(2) + "\\n␞\\n" + نو.Get(3)
    os.WriteFile(انبارمسیر(), متن)
end
'''
# identifiers in the English-keyword source must not carry ZWNJ: the local
# variable بخش‌ها is renamed to بخشها (see the replace below)
storage = storage.replace('بخش‌ها', 'بخشها')
L[s0:s1] = storage.split('\n') + ['']

# ---------------------------------------------------------------- 2) icon mapping + display
def G(cp):
    return chr(cp)

pairs = [
    ("\U0001F6E2\uFE0F", 0xf613), ("\U0001F6E2", 0xf613),   # oil can
    ("\U0001F300", 0xf0b0),                                   # air filter
    ("\u2744\uFE0F", 0xf2dc), ("\u2744", 0xf2dc),             # snowflake
    ("\u26A1", 0xf0e7),                                       # bolt (spark plug)
    ("\U0001F6DE", 0xf51f),                                   # disc (tires / brake pads)
    ("\U0001F4A7", 0xf043),                                   # droplet (coolant)
    ("\u2699\uFE0F", 0xf013), ("\u2699", 0xf013),             # gear (manual gearbox)
    ("\U0001F501", 0xe4bb),                                   # timing belt
    ("\U0001F50B", 0xf240),                                   # battery
    ("\U0001F50D", 0xf002),                                   # inspection
    ("\u26FD", 0xf52f),                                       # fuel filter
    ("\U0001F6D1", 0xf576),                                   # brake fluid
    ("\U0001F504", 0xf021),                                   # automatic gearbox
    ("\U0001F4A8", 0xf625),                                   # CNG performance
    ("\U0001F9EF", 0xf134),                                   # CNG tank
    ("\U0001F9EA", 0xf0c3),                                   # hydrostatic test
    ("\U0001F4C5", 0xf073),                                   # calendar
    ("\U0001F527", 0xf0ad),                                   # wrench
    ("\u26D4", 0xf057),                                       # overdue
    ("\u26A0\uFE0F", 0xf071), ("\u26A0", 0xf071),             # warning
    ("\u2705", 0xf058),                                       # ok
    ("\U0001F4B0", 0xf51e),                                   # coins
    ("\U0001F698", 0xf1b9),                                   # hero car
    ("\u2713", 0xf00c),                                       # check
    ("\U0001F5D1", 0xf2ed),                                   # trash
    ("\u2715", 0xf00d),                                       # close
    ("\U0001F9F0", 0xf552),                                   # toolbox (empty services)
    ("\U0001F4CB", 0xf46d),                                   # clipboard (empty history)
]
g = '''// ---------- نماد: ایموجی در وب، گلیف Font Awesome در اندروید/بومی ----------
pure func نماد(نشانه: str): str:
    if SALAM_UI_WEB:
        ret نشانه
    end
'''
for emo, cp in pairs:
    g += '    if نشانه == "%s":\n        ret "%s"\n    end\n' % (emo, G(cp))
g += '    ret "%s"\nend\n' % G(0xf0ad)
k = find(lambda i, l: nz(l).strip().startswith(nz('// ---------- بخش‌های نمایشی')))
L[k:k] = g.split('\n')

def sub_all(old, new, count):
    hits = [i for i, l in enumerate(L) if old in l]
    assert len(hits) == count, (old, len(hits), hits[:5])
    for i in hits:
        L[i] = L[i].replace(old, new)

sub_all('content = "✓ انجام شد"', 'content = نماد("✓") + " انجام شد"', 1)
sub_all('content = "🗑"', 'content = نماد("🗑")', 2)
sub_all('content = "✕"', 'content = نماد("✕")', 3)
sub_all('content = "🚘"', 'content = نماد("🚘")', 1)
sub_all('content = "📅 " + ', 'content = نماد("📅") + " " + ', 1)
sub_all('content = "🧰"', 'content = نماد("🧰")', 1)
sub_all('content = "📋"', 'content = نماد("📋")', 1)
sub_all('content = "⚠️ " + ', 'content = نماد("⚠️") + " " + ', 3)
sub_all('? "✅ " : "⚠️ ") + ', '? نماد("✅") : نماد("⚠️")) + " " + ', 1)
sub_all('    ret س.آیکون + " " + س.نام', '    ret نماد(س.آیکون) + " " + س.نام', 1)
# آیکون‌وضعیت body
a0 = find(lambda i, l: nz(l).strip() == 'pure func آیکونوضعیت(حالت: int): str:')
a1 = next(i for i in range(a0 + 1, len(L)) if L[i] == 'end')
body = L[a0 + 1:a1]
body = [b.replace('ret "⛔"', 'ret نماد("⛔")').replace('ret "⚠️"', 'ret نماد("⚠️")').replace('ret "✅"', 'ret نماد("✅")') for b in body]
L[a0 + 1:a1] = body
# کاشی‌آیکون content
kk = find(lambda i, l: nz(l).strip() == 'component کاشیآیکون(آیکون: str, زمینه: str):')
kc = next(i for i in range(kk, kk + 20) if nz(L[i]).strip() == 'content = آیکون')
L[kc] = L[kc].replace('content = آیکون', 'content = نماد(آیکون)')
# دکمه‌آیکون content
dk = find(lambda i, l: nz(l).strip() == 'component دکمهآیکون(آیکون: str):')
dc = next(i for i in range(dk, dk + 20) if nz(L[i]).strip() == 'content = آیکون')
L[dc] = L[dc].replace('content = آیکون', 'content = نماد(آیکون)')
# preview row icon
pr = find(lambda i, l: nz(l).strip() == 'content = ردیف.آیکون')
L[pr] = L[pr].replace('content = ردیف.آیکون', 'content = نماد(ردیف.آیکون)')

# font family on every element that shows a mapped glyph
targets = [i for i, l in enumerate(L) if l.lstrip().startswith('content = ') and 'نماد(' in l]
targets.append(find(lambda i, l: nz(l).strip().startswith('content = آیکونوضعیت(حالت)')))
for i in sorted(targets, reverse=True):
    indent = L[i][:len(L[i]) - len(L[i].lstrip())]
    L.insert(i, indent + FONTLINE)
# log-service select: options carry icon + title
ls = find(lambda i, l: l.strip() == 'id = "log-service"')
ind = L[ls][:len(L[ls]) - len(L[ls].lstrip())]
L.insert(ls + 1, ind + FONTLINE)

# ---------------------------------------------------------------- 3) icon picker + web-only custom icon input
icons = ["🛢️", "🌀", "❄️", "⚡", "⛽", "💧", "🛑", "🔁", "⚙️", "🔄", "🛞", "🔋", "🔍", "🔧", "💨", "🧯", "🧪", "📅"]
b0 = find(lambda i, l: l.strip() == 'دکمهآیکون:' and i + 1 < len(L) and L[i + 1].strip() == 'آیکون = "🛢️"')
b_ind = L[b0][:len(L[b0]) - len(L[b0].lstrip())]
ib = next(i for i in range(b0, len(L)) if L[i].strip() == 'input:' and L[i].startswith(b_ind))
ie = next(i for i in range(ib, len(L)) if L[i] == b_ind + 'end')
picker = []
for ic in icons:
    picker.append(b_ind + 'دکمهآیکون:')
    picker.append(b_ind + '    آیکون = "%s"' % ic)
    picker.append(b_ind + 'end')
L[b0:ib] = picker
# recompute ib/ie after replacing the picker
ib = next(i for i in range(b0, len(L)) if L[i].strip() == 'input:' and L[i].startswith(b_ind))
ie = next(i for i in range(ib, len(L)) if L[i] == b_ind + 'end')
block = L[ib:ie + 1]
block_wrapped = [b_ind + 'if SALAM_UI_WEB:'] + [('    ' + l) if l.strip() else l for l in block] + [b_ind + 'end']
L[ib:ie + 1] = block_wrapped

# ---------------------------------------------------------------- 4) performance: no shadows, flat hero
L[:] = [l for l in L if not l.lstrip().startswith('shadow = ')]
g0 = find(lambda i, l: l.strip() == 'background = linear(135deg, #0f172a, #1e3a8a)')
L[g0] = L[g0].replace('linear(135deg, #0f172a, #1e3a8a)', '"#172554"')

# ---------------------------------------------------------------- 5) labels around typed fields
fields = [
    ("نام خودرو", "car-name"),
    ("کارکرد فعلی (کیلومتر)", "car-km"),
    ("عنوان سرویس", "svc-title"),
    ("هر چند کیلومتر؟", "svc-km"),
    ("هر چند ماه؟", "svc-months"),
    ("کیلومتر آخرین سرویس", "svc-last-km"),
    ("تاریخ آخرین سرویس (۱۴۰۵/۱۰/۰۵)", "svc-last-date"),
    ("عنوان", "log-title"),
    ("تاریخ (۱۴۰۵/۱۰/۰۵)", "log-date"),
    ("کیلومتر خودرو", "log-km"),
    ("هزینه (تومان) — اختیاری", "log-cost"),
    ("توضیحات — اختیاری", "log-note"),
]
for cap, fid in fields:
    c = find(lambda i, l, cap=cap: l.strip() == 'content = "%s"' % cap)
    # the span block
    sp = next(i for i in range(c, c - 12, -1) if L[i].strip() == 'span:')
    sp_ind = len(L[sp]) - len(L[sp].lstrip())
    # its parent field box
    par = next(i for i in range(sp - 1, sp - 16, -1) if L[i].strip() == 'box:' and (len(L[i]) - len(L[i].lstrip())) == sp_ind - 4)
    L[par] = L[par].replace('box:', 'label:', 1)
    L.insert(par + 1, ' ' * (sp_ind) + 'for = "%s"' % fid)
    # the input after the span block (indices shifted by the insert)
    sp2 = sp + 1
    inp = next(i for i in range(sp2, sp2 + 16) if L[i].strip() == 'input:' and (len(L[i]) - len(L[i].lstrip())) == sp_ind)
    L.insert(inp + 1, ' ' * (sp_ind + 4) + 'id = "%s"' % fid)

open(p, 'w', encoding='utf-8').write('\n'.join(L))
print('patch_v2 applied; lines:', len(L))
