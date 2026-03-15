"""
Run this once to generate assets/icon.ico
Requires: pip install Pillow
"""
import os
from PIL import Image, ImageDraw, ImageFont

os.makedirs("assets", exist_ok=True)

SIZE = 256
img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)

# Background rounded square
def rounded_rect(draw, xy, radius, fill):
    x0,y0,x1,y1 = xy
    draw.rectangle([x0+radius, y0, x1-radius, y1], fill=fill)
    draw.rectangle([x0, y0+radius, x1, y1-radius], fill=fill)
    draw.ellipse([x0, y0, x0+radius*2, y0+radius*2], fill=fill)
    draw.ellipse([x1-radius*2, y0, x1, y0+radius*2], fill=fill)
    draw.ellipse([x0, y1-radius*2, x0+radius*2, y1], fill=fill)
    draw.ellipse([x1-radius*2, y1-radius*2, x1, y1], fill=fill)

# Dark bg
rounded_rect(draw, (8, 8, SIZE-8, SIZE-8), 36, (30, 30, 30, 255))

# Blue accent circle
draw.ellipse([40, 40, SIZE-40, SIZE-40], outline=(86, 156, 214, 255), width=10)

# Brain emoji fallback: draw a simple "DSA" text
try:
    font_big = ImageFont.truetype("arial.ttf", 72)
    font_small = ImageFont.truetype("arial.ttf", 36)
except:
    font_big = ImageFont.load_default()
    font_small = ImageFont.load_default()

# Draw "DSA"
draw.text((SIZE//2, SIZE//2 - 20), "DSA", fill=(86,156,214,255), font=font_big, anchor="mm")
draw.text((SIZE//2, SIZE//2 + 52), "tracker", fill=(133,133,133,255), font=font_small, anchor="mm")

# Save as multi-size ICO
sizes = [(16,16),(32,32),(48,48),(64,64),(128,128),(256,256)]
icons = []
for s in sizes:
    icons.append(img.resize(s, Image.LANCZOS))

icons[0].save(
    "assets/icon.ico",
    format="ICO",
    sizes=[(s,s) for s in [16,32,48,64,128,256]],
    append_images=icons[1:]
)
print("✅ assets/icon.ico generated!")
