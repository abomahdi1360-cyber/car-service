# -*- coding: utf-8 -*-
"""Make main.en.salam build for Android (native) as well as the web:
   - cross-platform storage (dom localStorage on web, gui.window SavedState on native)
   - window title updates only on the web
   - head links (web font / favicon) only on the web
   - drop the unused رنگ‌الگو helper (error on native)
"""
import sys
p = 'main.en.salam'
s = open(p, encoding='utf-8').read()
lines = s.split('\n')

# identifiers (built by concatenation so that they never contain ZWNJ)
I_READ = 'انبار' + 'خوان'
I_WRITE = 'انبار' + 'نویس'
I_SLOT = 'انبار' + 'شماره'
I_TITLE = 'به' + 'روزرسانی' + 'عنوان'
I_PARTS = 'بخش' + 'ها'
I_KEY = 'کلید'
I_VAL = 'مقدار'
I_N = 'ن'
I_NEW = 'نو'
I_IDX = 'شماره'
I_RAGE = 'رنگ' + 'الگو'

def nz(t):
    return t.replace('\u200c', '')

if I_READ in s:
    sys.exit('already patched')

# ---------- 1) import gui.window ----------
imports = [k for k, l in enumerate(lines) if nz(l).strip() == 'import dom']
assert len(imports) == 1, imports
lines.insert(imports[0] + 1, 'import gui.window')

# ---------- 2) storage wrappers ----------
k = next(k for k, l in enumerate(lines) if l.startswith('func ') and '(): str:' in l and 'بارگذارینام' in nz(l))
wrappers = '''// ---------- انبار داده: وب localStorage، اندروید/بومی وضعیت ذخیره‌شده ----------
func @SLOT@(@KEY@: str): int:
    if @KEY@ == "carapp.name":
        ret 0
    end
    if @KEY@ == "carapp.km":
        ret 1
    end
    if @KEY@ == "carapp.services":
        ret 2
    end
    if @KEY@ == "carapp.logs":
        ret 3
    end
    ret 0
end

@leak "دادهٔ ذخیره‌شده تا پایان اجرا می‌ماند"
func @READ@(@KEY@: str): str:
    if SALAM_UI_WEB:
        ret dom.StoreGetStr(@KEY@)
    end
    @PARTS@ := str.Split(window.SavedState(), "\\n␞\\n")
    @IDX@ := @SLOT@(@KEY@)
    if @IDX@ >= 0 and @IDX@ < @PARTS@.Len():
        ret @PARTS@.Get(@IDX@)
    end
    ret ""
end

@leak "دادهٔ ذخیره‌شده تا پایان اجرا می‌ماند"
func @WRITE@(@KEY@: str, @VAL@: str):
    if SALAM_UI_WEB:
        dom.StoreSetStr(@KEY@, @VAL@)
        ret
    end
    @PARTS@ := str.Split(window.SavedState(), "\\n␞\\n")
    mut @NEW@ := Vector {} as Vector<str>
    repeat 4 in @N@:
        if @N@ < @PARTS@.Len():
            @NEW@.Push(@PARTS@.Get(@N@))
        else:
            @NEW@.Push("")
        end
    end
    @NEW@.Set(@SLOT@(@KEY@), @VAL@)
    window.SetSavedState(@NEW@.Get(0) + "\\n␞\\n" + @NEW@.Get(1) + "\\n␞\\n" + @NEW@.Get(2) + "\\n␞\\n" + @NEW@.Get(3))
end'''
for a, b in [('@SLOT@', I_SLOT), ('@READ@', I_READ), ('@WRITE@', I_WRITE), ('@PARTS@', I_PARTS),
             ('@KEY@', I_KEY), ('@VAL@', I_VAL), ('@N@', I_N), ('@NEW@', I_NEW), ('@IDX@', I_IDX)]:
    wrappers = wrappers.replace(a, b)
lines[k:k] = wrappers.split('\n') + ['']

# replace direct dom storage calls
for idx in range(len(lines)):
    lines[idx] = lines[idx].replace('dom.StoreGetStr(', I_READ + '(').replace('dom.StoreSetStr(', I_WRITE + '(')

# ---------- 3) wrap the title updater body in `if SALAM_UI_WEB:` ----------
t0 = next(k for k, l in enumerate(lines) if nz(l).strip() == 'func ' + I_TITLE + '():')
t1 = next(k for k in range(t0 + 1, len(lines)) if lines[k] == 'end')
body = lines[t0 + 1:t1]
wrapped = ['    if SALAM_UI_WEB:'] + [('    ' + l) if l.strip() else l for l in body] + ['    end', 'end']
lines[t0 + 1:t1 + 1] = wrapped

# ---------- 4) remove the unused رنگ‌الگو helper ----------
g0 = next(k for k, l in enumerate(lines) if nz(l).strip() == 'pure func ' + I_RAGE + '(' + 'رنگ' + ': str): str:')
g1 = next(k for k in range(g0, len(lines)) if lines[k] == 'end')
if g1 + 1 < len(lines) and lines[g1 + 1].strip() == '':
    g1 += 1
lines[g0:g1 + 1] = []

# ---------- 5) wrap head links in `if SALAM_UI_WEB:` ----------
h0 = next(k for k, l in enumerate(lines) if nz(l).strip() == 'head link:')
h1 = next(k for k in range(h0 + 1, len(lines)) if nz(lines[k]).strip() == 'head link:')
blk_end = h1 + 4
assert nz(lines[h0 + 3]).strip() == 'end' and nz(lines[blk_end - 1]).strip() == 'end', (lines[h0 + 3], lines[blk_end - 1])
block = lines[h0:blk_end]
lines[h0:blk_end] = ['    if SALAM_UI_WEB:'] + ['    ' + l for l in block] + ['    end']

open(p, 'w', encoding='utf-8').write('\n'.join(lines))
print('android patch applied; lines:', len(lines))
