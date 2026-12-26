# -*- coding: utf-8 -*-
"""Generate the launcher icon (512x512) for the car-service app."""
from PIL import Image, ImageDraw

S = 4                      # supersample factor
W = 512 * S

def rr(d, box, r, fill):
    d.rounded_rectangle(box, radius=r, fill=fill)

img = Image.new('RGBA', (W, W), (0, 0, 0, 0))
d = ImageDraw.Draw(img)

# rounded-square background with vertical gradient
mask = Image.new('L', (W, W), 0)
ImageDraw.Draw(mask).rounded_rectangle((0, 0, W - 1, W - 1), radius=112 * S, fill=255)
grad = Image.new('RGBA', (W, W))
gd = ImageDraw.Draw(grad)
top = (15, 23, 42)        # #0f172a
bot = (30, 58, 138)       # #1e3a8a
for y in range(W):
    t = y / (W - 1)
    # diagonal-ish gradient: slightly lighter towards bottom-left
    c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
    gd.line([(0, y), (W, y)], fill=c + (255,))
img.paste(grad, (0, 0), mask)
d = ImageDraw.Draw(img)

# soft glow circle behind the car
glow = Image.new('RGBA', (W, W), (0, 0, 0, 0))
ImageDraw.Draw(glow).ellipse((92 * S, 120 * S, 440 * S, 470 * S), fill=(56, 189, 248, 42))
img.alpha_composite(glow)
d = ImageDraw.Draw(img)

P = S  # shorthand

# road line
rr(d, (84 * P, 408 * P, 428 * P, 420 * P), 6 * P, (56, 189, 248, 70))

# car cabin (roof)
rr(d, (148 * P, 158 * P, 372 * P, 292 * P), 46 * P, (186, 230, 253, 255))

# windows
rr(d, (172 * P, 180 * P, 250 * P, 252 * P), 16 * P, (15, 23, 42, 255))
rr(d, (270 * P, 180 * P, 348 * P, 252 * P), 16 * P, (15, 23, 42, 255))
# window shine
rr(d, (186 * P, 192 * P, 204 * P, 240 * P), 6 * P, (56, 189, 248, 200))
rr(d, (284 * P, 192 * P, 302 * P, 240 * P), 6 * P, (56, 189, 248, 200))

# car body
rr(d, (74 * P, 236 * P, 446 * P, 356 * P), 44 * P, (240, 249, 255, 255))

# body accent stripe
rr(d, (104 * P, 296 * P, 416 * P, 308 * P), 6 * P, (125, 211, 252, 255))

# headlights
rr(d, (86 * P, 262 * P, 122 * P, 284 * P), 10 * P, (56, 189, 248, 255))
rr(d, (398 * P, 262 * P, 434 * P, 284 * P), 10 * P, (56, 189, 248, 255))

# wheels
for cx in (164, 356):
    d.ellipse(((cx - 50) * P, (356 - 50) * P, (cx + 50) * P, (356 + 50) * P), fill=(15, 23, 42, 255))
    d.ellipse(((cx - 24) * P, (356 - 24) * P, (cx + 24) * P, (356 + 24) * P), fill=(56, 189, 248, 255))
    d.ellipse(((cx - 9) * P, (356 - 9) * P, (cx + 9) * P, (356 + 9) * P), fill=(15, 23, 42, 255))

# badge: green circle with white check mark (service done)
bx, by, br = 408, 128, 58
d.ellipse(((bx - br) * P, (by - br) * P, (bx + br) * P, (by + br) * P), fill=(16, 185, 129, 255))
d.ellipse(((bx - br + 8) * P, (by - br + 8) * P, (bx + br - 8) * P, (by + br - 8) * P), outline=(255, 255, 255, 255), width=5 * P)
d.line([((bx - 24) * P, (by + 2) * P), ((bx - 6) * P, (by + 20) * P), ((bx + 28) * P, (by - 20) * P)],
       fill=(255, 255, 255, 255), width=13 * P, joint='curve')
# round the check ends
for (cx, cy) in [((bx - 24), (by + 2)), ((bx + 28), (by - 20))]:
    d.ellipse(((cx - 6.5) * P, (cy - 6.5) * P, (cx + 6.5) * P, (cy + 6.5) * P), fill=(255, 255, 255, 255))

img = img.resize((512, 512), Image.LANCZOS)
img.save('icon.png')
print('icon saved', img.size)
