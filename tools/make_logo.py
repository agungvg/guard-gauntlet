"""Premium glossy coin-emblem logo: gold coin ring + teal shield + check."""
from PIL import Image, ImageDraw, ImageFilter

S = 2048
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
cx = cy = S // 2

# coin body: layered gold rings for a struck-metal feel
for r, col in [(980, (146, 96, 0)), (940, (255, 184, 0)), (880, (255, 205, 60)),
               (820, (232, 154, 0)), (770, (20, 20, 20))]:
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (255,))
# coin reeding ticks
import math
for i in range(72):
    a = math.radians(i * 5)
    x1, y1 = cx + 895 * math.cos(a), cy + 895 * math.sin(a)
    x2, y2 = cx + 935 * math.cos(a), cy + 935 * math.sin(a)
    d.line([x1, y1, x2, y2], fill=(146, 96, 0, 255), width=14)

# shield
def shield(scale, dy=0):
    w, top, bot = 470 * scale, cy - 520 * scale + dy, cy + 560 * scale + dy
    pts = [(cx - w, top), (cx + w, top), (cx + w, cy + 60 * scale + dy)]
    for t in range(21):  # curve to bottom point, right side
        f = t / 20
        x = cx + w * (1 - f ** 1.6)
        y = cy + 60 * scale + dy + (bot - cy - 60 * scale) * f
        pts.append((x, y))
    for t in range(20, -1, -1):
        f = t / 20
        x = cx - w * (1 - f ** 1.6)
        y = cy + 60 * scale + dy + (bot - cy - 60 * scale) * f
        pts.append((x, y))
    pts.append((cx - w, cy + 60 * scale + dy))
    return pts

d.polygon(shield(1.06), fill=(255, 246, 229, 255))          # cream rim
d.polygon(shield(1.0), fill=(0, 168, 143, 255))             # teal body
d.polygon(shield(0.86), fill=(0, 140, 120, 255))            # inner shade

# bold check (the ALLOW verdict) cut across the shield
d.line([(cx - 300, cy + 10), (cx - 90, cy + 230), (cx + 340, cy - 260)],
       fill=(255, 246, 229, 255), width=150, joint="curve")
# red stamp dot (the BLOCK verdict) top-right of shield
d.ellipse([cx + 250, cy - 560, cx + 470, cy - 340], fill=(255, 77, 46, 255),
          outline=(255, 246, 229, 255), width=26)
d.line([(cx + 300, cy - 510), (cx + 420, cy - 390)], fill=(255, 246, 229, 255), width=52)
d.line([(cx + 420, cy - 510), (cx + 300, cy - 390)], fill=(255, 246, 229, 255), width=52)

# gloss sweep
gloss = Image.new("RGBA", (S, S), (0, 0, 0, 0))
gd = ImageDraw.Draw(gloss)
gd.ellipse([cx - 820, cy - 980, cx + 500, cy - 60], fill=(255, 255, 255, 70))
gloss = gloss.filter(ImageFilter.GaussianBlur(90))
mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(mask).ellipse([cx - 770, cy - 770, cx + 770, cy + 770], fill=255)
img.paste(Image.composite(gloss, Image.new("RGBA", (S, S), (0, 0, 0, 0)), mask), (0, 0), gloss)

img.resize((1024, 1024), Image.LANCZOS).save("assets/logo.png")
img.resize((256, 256), Image.LANCZOS).save("assets/logo-256.png")
print("logo written")
