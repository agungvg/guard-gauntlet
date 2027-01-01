"""Luxury coin-emblem logo: gold coin ring (unchanged) + ornate emerald shield.

Ring model preserved from v1 (struck gold coin, reeded ticks, dark field).
Shield upgraded: layered gold bevel frame, faceted emerald enamel, pinstripe,
rivets, crown gem, embossed gold check, ruby BLOCK badge.
"""
import math
from PIL import Image, ImageDraw, ImageFilter, ImageChops

S = 2048
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
cx = cy = S // 2

# --- coin body: layered gold rings (ring model unchanged) ---
for r, col in [(980, (146, 96, 0)), (940, (255, 184, 0)), (880, (255, 205, 60)),
               (820, (232, 154, 0)), (770, (20, 20, 20))]:
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (255,))
for i in range(72):
    a = math.radians(i * 5)
    x1, y1 = cx + 895 * math.cos(a), cy + 895 * math.sin(a)
    x2, y2 = cx + 935 * math.cos(a), cy + 935 * math.sin(a)
    d.line([x1, y1, x2, y2], fill=(146, 96, 0, 255), width=14)

# gloss sweep over coin field (before shield, so shield stays rich)
gloss = Image.new("RGBA", (S, S), (0, 0, 0, 0))
ImageDraw.Draw(gloss).ellipse([cx - 820, cy - 980, cx + 500, cy - 60], fill=(255, 255, 255, 62))
gloss = gloss.filter(ImageFilter.GaussianBlur(90))
mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(mask).ellipse([cx - 770, cy - 770, cx + 770, cy + 770], fill=255)
gloss.putalpha(ImageChops.multiply(gloss.getchannel("A"), mask))
img.alpha_composite(gloss)
d = ImageDraw.Draw(img)

# --- helpers ---
def shield(scale, dy=0):
    """Ornate heater shield: chamfered crown top, curved sides to a point."""
    w = 470 * scale
    top = cy - 520 * scale + dy
    bot = cy + 575 * scale + dy
    shoulder = cy + 40 * scale + dy
    pts = [(cx - w, top + 55 * scale), (cx - w + 70 * scale, top),
           (cx - 150 * scale, top), (cx, top - 42 * scale),  # crown peak
           (cx + 150 * scale, top), (cx + w - 70 * scale, top),
           (cx + w, top + 55 * scale), (cx + w, shoulder)]
    for t in range(1, 25):
        f = t / 24
        pts.append((cx + w * (1 - f ** 1.7), shoulder + (bot - shoulder) * f))
    for t in range(23, -1, -1):
        f = t / 24
        pts.append((cx - w * (1 - f ** 1.7), shoulder + (bot - shoulder) * f))
    pts.append((cx - w, shoulder))
    return pts

def gradient_layer(pts, top_col, bot_col):
    """Vertical gradient clipped to polygon pts, composited onto img."""
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    grad = Image.new("RGBA", (S, S))
    gd = ImageDraw.Draw(grad)
    ys = [p[1] for p in pts]
    y0, y1 = min(ys), max(ys)
    for y in range(S):
        f = min(1.0, max(0.0, (y - y0) / max(1.0, y1 - y0)))
        col = tuple(int(top_col[i] + (bot_col[i] - top_col[i]) * f) for i in range(3))
        gd.line([(0, y), (S, y)], fill=col + (255,))
    img.paste(grad, (0, 0), mask)
    return mask

# --- shield drop shadow ---
shadow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
ImageDraw.Draw(shadow).polygon(shield(1.10, dy=26), fill=(0, 0, 0, 170))
img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(28)))
d = ImageDraw.Draw(img)

# --- layered gold bevel frame ---
gradient_layer(shield(1.145), (122, 78, 0), (74, 44, 0))          # dark bronze edge
gradient_layer(shield(1.105), (255, 208, 74), (176, 112, 0))     # bright gold bevel
gradient_layer(shield(1.06), (232, 164, 18), (128, 80, 0))       # inner gold step
d = ImageDraw.Draw(img)
d.line(shield(1.105) + [shield(1.105)[0]], fill=(255, 226, 140, 255), width=6)

# --- emerald enamel body with facets ---
body_mask = gradient_layer(shield(1.0), (0, 196, 168), (0, 92, 82))
facet = Image.new("RGBA", (S, S), (0, 0, 0, 0))
fd = ImageDraw.Draw(facet)
fd.polygon([(cx - 470, cy - 520), (cx, cy - 562), (cx, cy + 575), (cx - 470, cy + 40)],
           fill=(255, 255, 255, 34))                                # left light facet
fd.polygon([(cx, cy - 562), (cx + 470, cy - 520), (cx + 470, cy + 40), (cx, cy + 575)],
           fill=(0, 40, 36, 46))                                    # right shade facet

# inner pinstripe + recessed inner shield
d.line(shield(0.90) + [shield(0.90)[0]], fill=(255, 214, 90, 255), width=9)
gradient_layer(shield(0.865), (0, 150, 130), (0, 74, 68))
d = ImageDraw.Draw(img)
d.line(shield(0.865) + [shield(0.865)[0]], fill=(0, 52, 48, 255), width=6)
facet.putalpha(ImageChops.multiply(facet.getchannel("A"), body_mask))
img.alpha_composite(facet)
d = ImageDraw.Draw(img)
# center ridge
ridge = Image.new("RGBA", (S, S), (0, 0, 0, 0))
ImageDraw.Draw(ridge).line([(cx, cy - 420), (cx, cy + 460)], fill=(255, 255, 255, 42), width=8)
img.alpha_composite(ridge.filter(ImageFilter.GaussianBlur(3)))
d = ImageDraw.Draw(img)

# --- rivets on the gold frame ---
for x, y in [(cx - 478, cy - 452), (cx + 478, cy - 452), (cx - 518, cy - 60),
             (cx + 518, cy - 60), (cx - 388, cy + 352), (cx + 388, cy + 352)]:
    d.ellipse([x - 24, y - 24, x + 24, y + 24], fill=(146, 96, 0, 255))
    d.ellipse([x - 18, y - 18, x + 18, y + 18], fill=(255, 214, 90, 255))
    d.ellipse([x - 10, y - 13, x + 2, y - 1], fill=(255, 246, 200, 255))

# --- crown gem (ruby diamond at shield peak) ---
gx, gy = cx, cy - 540
d.polygon([(gx, gy - 72), (gx + 56, gy), (gx, gy + 82), (gx - 56, gy)],
          fill=(165, 12, 34, 255), outline=(255, 214, 90, 255), width=12)
d.polygon([(gx, gy - 72), (gx + 56, gy), (gx, gy)], fill=(235, 64, 92, 255))
d.polygon([(gx, gy - 72), (gx, gy), (gx - 56, gy)], fill=(205, 28, 56, 255))

# --- embossed gold check (ALLOW), clean polygon ---
def check_poly(inset=0, dy=0):
    # outer silhouette: left arm, valley, long right arm
    return [(cx - 330 + inset, cy - 30 + inset + dy), (cx - 95, cy + 205 - inset + dy),
            (cx + 360 - inset, cy - 300 + inset + dy), (cx + 455 - inset, cy - 205 + inset + dy),
            (cx - 95, cy + 345 - inset + dy), (cx - 425 + inset, cy + 65 - inset + dy)]
d.polygon(check_poly(0, 26), fill=(0, 44, 40, 220))
d.polygon(check_poly(0), fill=(146, 96, 0, 255))
d.polygon(check_poly(15), fill=(255, 196, 40, 255))
d.polygon(check_poly(36, -5), fill=(255, 250, 230, 255))

# --- ruby BLOCK badge, gold-rimmed ---
bx, by, br = cx + 360, cy - 450, 118
d.ellipse([bx - br - 14, by - br - 14, bx + br + 14, by + br + 14], fill=(146, 96, 0, 255))
badge_mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(badge_mask).ellipse([bx - br, by - br, bx + br, by + br], fill=255)
grad = Image.new("RGBA", (S, S))
gd = ImageDraw.Draw(grad)
for y in range(S):
    f = min(1.0, max(0.0, (y - (by - br)) / (2 * br)))
    gd.line([(0, y), (S, y)], fill=(int(255 - 90 * f), int(96 - 70 * f), int(70 - 30 * f), 255))
img.paste(grad, (0, 0), badge_mask)
d = ImageDraw.Draw(img)
d.ellipse([bx - br, by - br, bx + br, by + br], outline=(255, 224, 130, 255), width=10)
def x_poly(half=58, arm=30, dy=0):
    pts=[]
    for sx, sy in [(1,-1),(1,1),(-1,1),(-1,-1)]:
        pass
    # plus sign rotated 45deg via polygon points
    import math as _m
    base=[(-arm,-half),(arm,-half),(arm,-arm),(half,-arm),(half,arm),(arm,arm),(arm,half),(-arm,half),(-arm,arm),(-half,arm),(-half,-arm),(-arm,-arm)]
    rot=[(bx + (x*_m.cos(_m.radians(45))-y*_m.sin(_m.radians(45))), by+dy + (x*_m.sin(_m.radians(45))+y*_m.cos(_m.radians(45)))) for x,y in base]
    return rot
d.polygon(x_poly(72, 21, 9), fill=(120, 10, 26, 255))
d.polygon(x_poly(72, 21), fill=(255, 246, 229, 255))


img.resize((1024, 1024), Image.LANCZOS).save("assets/logo.png")
img.resize((256, 256), Image.LANCZOS).save("assets/logo-256.png")
print("luxury logo written")
