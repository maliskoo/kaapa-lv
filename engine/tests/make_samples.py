"""Builds tiny sample feeds + synthetic packshots for the tests (no real shop data)."""
import csv
import os
import random

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(__file__)
IMG = os.path.join(HERE, "images")
FEEDS = os.path.join(HERE, "feeds")
os.makedirs(IMG, exist_ok=True)
os.makedirs(FEEDS, exist_ok=True)


def shoe(name, body, sole, swoosh=None, shift=0, scale=1.0, seed=0):
    im = Image.new("RGB", (400, 400), (246, 246, 246))
    d = ImageDraw.Draw(im)
    s = scale
    o = shift
    d.polygon([(60*s+o, 250*s), (90*s+o, 170*s), (190*s+o, 150*s), (300*s+o, 200*s), (350*s+o, 250*s)], fill=body)
    d.rectangle([55*s+o, 250*s, 355*s+o, 280*s], fill=sole)
    if swoosh:
        d.polygon([(120*s+o, 235*s), (300*s+o, 190*s), (170*s+o, 245*s)], fill=swoosh)
    rnd = random.Random(seed)
    for _ in range(40):  # stitching/texture so keypoints exist
        x, y = rnd.randint(int(100*s+o), int(320*s+o)), rnd.randint(int(180*s), int(245*s))
        d.ellipse([x, y, x+4, y+4], fill=tuple(max(0, c-40) for c in body))
    im.save(os.path.join(IMG, name), quality=90)


def jeans(name, color, leg_gap, seed=0):
    im = Image.new("RGB", (400, 400), (246, 246, 246))
    d = ImageDraw.Draw(im)
    d.rectangle([130, 60, 270, 120], fill=color)
    d.polygon([(130, 120), (200 - leg_gap, 120), (190 - leg_gap, 360), (120, 360)], fill=color)
    d.polygon([(200 + leg_gap, 120), (270, 120), (280, 360), (210 + leg_gap, 360)], fill=color)
    rnd = random.Random(seed)
    for _ in range(60):
        x, y = rnd.randint(135, 265), rnd.randint(65, 350)
        d.point((x, y), fill=(200, 160, 60))
    im.save(os.path.join(IMG, name), quality=90)


def hoodie(name, color, seed, blur=0):
    im = Image.new("RGB", (400, 400), (250, 250, 250))
    d = ImageDraw.Draw(im)
    d.rectangle([120, 110, 280, 340], fill=color)
    d.polygon([(120, 110), (60, 300), (95, 310), (120, 200)], fill=color)
    d.polygon([(280, 110), (340, 300), (305, 310), (280, 200)], fill=color)
    d.ellipse([160, 60, 240, 140], fill=color)
    rnd = random.Random(seed)
    for _ in range(50):
        x, y = rnd.randint(130, 270), rnd.randint(120, 330)
        d.rectangle([x, y, x+3, y+3], fill=tuple(min(255, c+50) for c in color))
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur)).resize((380, 380))
    im.save(os.path.join(IMG, name), quality=85)


# --- packshots (the same SKU reuses the brand photo with small differences per shop)
shoe("af1_white_z.jpg", (240, 240, 240), (225, 225, 225), (230, 230, 230), seed=1)
shoe("af1_white_ay.jpg", (240, 240, 240), (225, 225, 225), (230, 230, 230), seed=1, shift=4)
shoe("af1_white_bs.jpg", (240, 240, 240), (225, 225, 225), (230, 230, 230), seed=1, scale=0.97)
shoe("samba_black_z.jpg", (25, 25, 25), (180, 140, 90), (240, 240, 240), seed=2)
shoe("samba_white_ay.jpg", (240, 240, 240), (180, 140, 90), (20, 20, 20), seed=2)
jeans("501_dark_z.jpg", (40, 55, 90), 6, seed=3)
jeans("501_dark_ay.jpg", (40, 55, 90), 6, seed=3)
jeans("511_dark_ay.jpg", (40, 55, 90), 14, seed=4)
hoodie("hood_grey_z.jpg", (130, 130, 135), seed=5)
hoodie("hood_grey_bs.jpg", (130, 130, 135), seed=5, blur=0.6)
# look-alike: same brand, same grey, but a cropped boxy zip model (different silhouette)
im = Image.new("RGB", (400, 400), (250, 250, 250)); d = ImageDraw.Draw(im)
d.rectangle([100, 120, 300, 280], fill=(128, 128, 133))
d.polygon([(100, 120), (40, 230), (75, 245), (100, 180)], fill=(128, 128, 133))
d.polygon([(300, 120), (360, 230), (325, 245), (300, 180)], fill=(128, 128, 133))
d.line([(200, 120), (200, 280)], fill=(60, 60, 60), width=4)
d.rectangle([170, 95, 230, 125], fill=(128, 128, 133))
im.save(os.path.join(IMG, "hood2_grey_ay.jpg"), quality=85)

AW = ["aw_product_id", "product_name", "brand_name", "colour", "search_price", "rrp_price", "currency",
      "aw_deep_link", "merchant_image_url", "mpn", "size", "ean", "in_stock"]


def write(shop, header, rows):
    with open(os.path.join(FEEDS, f"{shop}.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


write("zalando", AW, [
    ["Z1", "Nike Sportswear AIR FORCE 1 '07 - Sneaker low - white", "Nike Sportswear", "white/white", "119.95", "119.95", "EUR", "https://example.com/z1", "af1_white_z.jpg", "CW2288-111", "42.5", "0194956623341", "1"],
    ["Z1", "Nike Sportswear AIR FORCE 1 '07 - Sneaker low - white", "Nike Sportswear", "white/white", "119.95", "119.95", "EUR", "https://example.com/z1", "af1_white_z.jpg", "CW2288-111", "43", "0194956623358", "0"],
    ["Z2", "adidas Originals SAMBA OG - Sneaker low - core black", "adidas Originals", "core black/white", "120.00", "", "EUR", "https://example.com/z2", "samba_black_z.jpg", "B75807", "42", "4060512069021", "1"],
    ["Z3", "Levi's® 501® ORIGINAL - Jeans Straight Leg - dark wash", "Levi's", "dark wash", "109.95", "", "EUR", "https://example.com/z3", "501_dark_z.jpg", "", "W32/L32", "", "1"],
    ["Z4", "Essential Hoodie - Sweatshirt - grey melange", "Northline", "grey melange", "59.99", "", "EUR", "https://example.com/z4", "hood_grey_z.jpg", "", "M", "", "1"],
])
write("aboutyou", AW, [
    ["A1", "NIKE Sneaker 'Air Force 1 '07' in Weiß", "NIKE", "weiß", "109.90", "119.90", "EUR", "https://example.com/a1", "af1_white_ay.jpg", "", "EU 42,5", "0194956623341", "1"],
    ["A2", "ADIDAS ORIGINALS Sneaker 'Samba OG' in Weiß", "ADIDAS ORIGINALS", "weiß / schwarz", "114.90", "", "EUR", "https://example.com/a2", "samba_white_ay.jpg", "B75806", "42", "4060512068994", "1"],
    ["A3", "LEVI'S ® Jeans '501® Original' in Dunkelblau", "LEVI'S", "dark wash", "99.90", "", "EUR", "https://example.com/a3", "501_dark_ay.jpg", "", "32/32", "", "1"],
    ["A4", "LEVI'S ® Jeans '511™ Slim' in Dunkelblau", "LEVI'S", "dark wash", "89.90", "", "EUR", "https://example.com/a4", "511_dark_ay.jpg", "", "32/32", "", "1"],
    ["A5", "Northline Sweatshirt 'Essential' in Grau", "Northline", "grau", "54.90", "", "EUR", "https://example.com/a5", "hood2_grey_ay.jpg", "", "M", "", "1"],
])
write("sportland", ["article_id", "name", "brand", "colour", "price", "rrp_price", "currency",
                     "link", "image", "mpn", "size", "ean", "available"], [
    ["B1", "Nike Air Force 1 07 Sneaker CW2288-111", "Nike", "WHITE", "89.00", "119.99", "EUR", "https://example.com/b1", "af1_white_bs.jpg", "", "US 9", "", "1"],
    ["B2", "Northline Essential Hoodie", "Northline", "Grey", "39.00", "59.99", "EUR", "https://example.com/b2", "hood_grey_bs.jpg", "", "L", "", "1"],
])
print("samples written")
