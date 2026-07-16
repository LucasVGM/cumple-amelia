"""
Genera og-image.png (1200x630) para el preview de WhatsApp/redes sociales
de la landing de cumpleanos de Amelia.

Requiere: Pillow (ya instalado en esta maquina, version 12.2.0)
Uso: python generate_og_image.py
"""

import math
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

random.seed(42)

W, H = 1200, 630

FONT_DIR = r"C:\Windows\Fonts"
FONT_BOLD = FONT_DIR + r"\segoeuib.ttf"
FONT_BLACK = FONT_DIR + r"\arialbd.ttf"
FONT_REGULAR = FONT_DIR + r"\segoeui.ttf"
FONT_EMOJI = FONT_DIR + r"\seguiemj.ttf"

PALETTE = [
    (255, 93, 162),   # pink
    (142, 92, 255),   # purple
    (255, 210, 63),   # yellow
    (46, 196, 182),   # teal
    (255, 159, 28),   # orange
    (255, 255, 255),  # white
]


def lerp_color(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def draw_gradient_background():
    img = Image.new("RGB", (W, H), (0, 0, 0))
    top = (74, 28, 140)      # #4a1c8c
    mid = (142, 45, 226)     # #8e2de2
    bottom = (255, 93, 162)  # #ff5da2

    px = img.load()
    for y in range(H):
        t = y / (H - 1)
        # diagonal-ish feel by mixing y with a bit of x later via overlay
        if t < 0.5:
            c = lerp_color(top, mid, t / 0.5)
        else:
            c = lerp_color(mid, bottom, (t - 0.5) / 0.5)
        for x in range(0, W, 1):
            px[x, y] = c
    return img


def draw_balloon(draw, cx, cy, w, h, color, string_color=(255, 255, 255)):
    # Balloon body (ellipse)
    bbox = [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2]
    draw.ellipse(bbox, fill=color)
    # Highlight
    hl_w, hl_h = w * 0.22, h * 0.16
    draw.ellipse(
        [cx - w * 0.22, cy - h * 0.28, cx - w * 0.22 + hl_w, cy - h * 0.28 + hl_h],
        fill=tuple(min(255, c + 60) for c in color),
    )
    # Knot (small triangle)
    knot_size = w * 0.08
    draw.polygon(
        [
            (cx - knot_size, cy + h / 2),
            (cx + knot_size, cy + h / 2),
            (cx, cy + h / 2 + knot_size * 1.4),
        ],
        fill=color,
    )
    # String
    string_start = (cx, cy + h / 2 + knot_size * 1.4)
    string_end = (cx + random.choice([-1, 1]) * 18, cy + h / 2 + 90)
    ctrl = (cx + random.choice([-1, 1]) * 30, cy + h / 2 + 45)
    steps = 20
    points = []
    for i in range(steps + 1):
        t = i / steps
        x = (1 - t) ** 2 * string_start[0] + 2 * (1 - t) * t * ctrl[0] + t ** 2 * string_end[0]
        y = (1 - t) ** 2 * string_start[1] + 2 * (1 - t) * t * ctrl[1] + t ** 2 * string_end[1]
        points.append((x, y))
    draw.line(points, fill=string_color, width=2)


def draw_confetti_piece(draw, x, y, size, color, shape, angle):
    if shape == "circle":
        draw.ellipse([x - size / 2, y - size / 2, x + size / 2, y + size / 2], fill=color)
    elif shape == "rect":
        rect_img = Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0))
        rd = ImageDraw.Draw(rect_img)
        rd.rectangle([size * 0.5, size * 0.75, size * 1.5, size * 1.25], fill=color)
        rect_img = rect_img.rotate(angle, resample=Image.BICUBIC)
        draw.bitmap  # placeholder no-op to keep draw referenced
        return rect_img, (int(x - size), int(y - size))
    elif shape == "triangle":
        pts = [
            (x, y - size / 2),
            (x - size / 2, y + size / 2),
            (x + size / 2, y + size / 2),
        ]
        draw.polygon(pts, fill=color)
    return None


def draw_text_with_outline(base_img, xy, text, font, fill, outline_color, outline_width, anchor="mm", align="center"):
    draw = ImageDraw.Draw(base_img)
    x, y = xy
    for dx in range(-outline_width, outline_width + 1):
        for dy in range(-outline_width, outline_width + 1):
            if dx == 0 and dy == 0:
                continue
            if dx * dx + dy * dy <= outline_width * outline_width + 1:
                draw.text((x + dx, y + dy), text, font=font, fill=outline_color, anchor=anchor, align=align)
    draw.text((x, y), text, font=font, fill=fill, anchor=anchor, align=align)


def draw_soft_shadow_text(base_img, xy, text, font, fill, anchor="mm", align="center", shadow_offset=(0, 6), shadow_blur=8, shadow_color=(0, 0, 0, 140)):
    shadow_layer = Image.new("RGBA", base_img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow_layer)
    sx, sy = xy[0] + shadow_offset[0], xy[1] + shadow_offset[1]
    sd.text((sx, sy), text, font=font, fill=shadow_color, anchor=anchor, align=align)
    shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(shadow_blur))
    base_img.alpha_composite(shadow_layer) if base_img.mode == "RGBA" else base_img.paste(
        Image.alpha_composite(base_img.convert("RGBA"), shadow_layer).convert("RGB")
    )


def main():
    img = draw_gradient_background().convert("RGBA")
    draw = ImageDraw.Draw(img)

    # --- Radial soft glow behind the center card area ---
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    gdraw.ellipse([W / 2 - 480, H / 2 - 260, W / 2 + 480, H / 2 + 260], fill=(255, 255, 255, 60))
    glow = glow.filter(ImageFilter.GaussianBlur(60))
    img = Image.alpha_composite(img, glow)
    draw = ImageDraw.Draw(img)

    # --- Confetti scattered across the whole canvas ---
    confetti_overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    co_draw = ImageDraw.Draw(confetti_overlay)
    shapes = ["circle", "rect", "triangle"]
    for _ in range(160):
        x = random.randint(0, W)
        y = random.randint(0, H)
        size = random.randint(8, 22)
        color = random.choice(PALETTE)
        shape = random.choice(shapes)
        angle = random.randint(0, 360)
        result = draw_confetti_piece(co_draw, x, y, size, color + (230,), shape, angle)
        if result is not None:
            rect_img, pos = result
            confetti_overlay.paste(rect_img, pos, rect_img)
    img = Image.alpha_composite(img, confetti_overlay)
    draw = ImageDraw.Draw(img)

    # --- Balloons (background, slightly randomized, behind text) ---
    balloon_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    b_draw = ImageDraw.Draw(balloon_layer)
    balloon_positions = [
        (110, 470, 130, 165, (255, 93, 162)),
        (210, 380, 100, 130, (255, 210, 63)),
        (1080, 470, 130, 165, (46, 196, 182)),
        (985, 370, 100, 130, (142, 92, 255)),
        (60, 200, 90, 115, (255, 159, 28)),
        (1140, 210, 95, 120, (255, 93, 162)),
    ]
    for cx, cy, w, h, color in balloon_positions:
        draw_balloon(b_draw, cx, cy, w, h, color)
    img = Image.alpha_composite(img, balloon_layer)
    draw = ImageDraw.Draw(img)

    # --- Semi-transparent card panel behind the text for contrast ---
    card_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    c_draw = ImageDraw.Draw(card_layer)
    card_box = [150, 150, W - 150, H - 115]
    c_draw.rounded_rectangle(card_box, radius=40, fill=(255, 255, 255, 235))
    card_layer = card_layer.filter(ImageFilter.GaussianBlur(0))
    img = Image.alpha_composite(img, card_layer)
    draw = ImageDraw.Draw(img)

    # --- Text content ---
    emoji_font_lg = ImageFont.truetype(FONT_EMOJI, 46)
    emoji_font_sm = ImageFont.truetype(FONT_EMOJI, 30)
    title_font = ImageFont.truetype(FONT_BOLD, 76)
    subtitle_font = ImageFont.truetype(FONT_REGULAR, 30)

    center_x = W // 2

    def draw_emoji_row(y, emojis, font, gap=18):
        # emojis: list of single emoji strings. Measure each and center the row.
        widths = []
        for e in emojis:
            bbox = draw.textbbox((0, 0), e, font=font, embedded_color=True)
            widths.append(bbox[2] - bbox[0])
        total_w = sum(widths) + gap * (len(emojis) - 1)
        x = center_x - total_w / 2
        for e, w in zip(emojis, widths):
            draw.text((x, y), e, font=font, embedded_color=True, anchor="lm")
            x += w + gap

    draw_emoji_row(225, ["\U0001F389", "\U0001F382", "\U0001F381"], emoji_font_lg)

    # Title in two lines, bold, with solid pink/purple color
    draw.text((center_x, 305), "¡Feliz Cumpleaños,", font=title_font, fill=(74, 28, 140), anchor="mm", align="center")
    draw.text((center_x, 390), "Amelia!", font=title_font, fill=(255, 93, 162), anchor="mm", align="center")

    # Subtitle, two lines (frase larga con jerga argentina) + trailing emoji on line 2
    subtitle_line1 = "Sumaste un año más de aguante."
    subtitle_line2 = "Que lo festejes como se debe "
    draw.text((center_x, 442), subtitle_line1, font=subtitle_font, fill=(90, 75, 115), anchor="mm", align="center")

    text_bbox = draw.textbbox((0, 0), subtitle_line2, font=subtitle_font)
    text_w = text_bbox[2] - text_bbox[0]
    emoji_bbox = draw.textbbox((0, 0), "\U0001F942", font=emoji_font_sm, embedded_color=True)
    emoji_w = emoji_bbox[2] - emoji_bbox[0]
    total_w = text_w + emoji_w
    start_x = center_x - total_w / 2
    draw.text((start_x, 482), subtitle_line2, font=subtitle_font, fill=(90, 75, 115), anchor="lm", align="center")
    draw.text((start_x + text_w, 482), "\U0001F942", font=emoji_font_sm, embedded_color=True, anchor="lm")

    draw_emoji_row(550, ["\U0001F388", "\U0001F38A", "\U0001F388"], emoji_font_sm, gap=24)

    final_img = img.convert("RGB")
    out_path = r"C:\Users\Lucas Sarmiento\Desktop\cumple-amelia\og-image.png"
    final_img.save(out_path, "PNG")
    print("Saved:", out_path, final_img.size)


if __name__ == "__main__":
    main()
