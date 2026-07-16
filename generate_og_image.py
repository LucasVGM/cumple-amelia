"""
Genera og-image.png (1200x630) para el preview de WhatsApp/redes sociales
de la landing de cumpleanos de Amelia.

Estilo "negro y dorado" (Black and Gold Modern Happy Birthday), inspirado en
la imagen de referencia que dejo el usuario en esta carpeta
("Black and Gold Modern Happy Birthday Card.png"): fondo negro, textura de
papel rasgado en los bordes, titulo "Feliz" en blanco/crema, "Cumpleaños" en
script dorado, garabatos tipo sketch (corona, globo, flecha espiral),
banderines blanco/negro y una franja tipo brochazo crema con el nombre en
cursiva dorada. Adaptado a formato horizontal 1200x630, sin foto de persona.

IMPORTANTE - "zona segura" del compositor de WhatsApp: el preview que se ve
mientras se ESCRIBE el mensaje (antes de enviarlo) recorta la imagen a un
thumbnail casi cuadrado centrado horizontalmente, aproximadamente
x=285 a x=915 (630px de ancho) sobre el canvas de 1200x630. Todo el texto
critico (titulo, nombre, subtitulo) tiene que quedar centrado y contenido
dentro de esa franja. Los elementos decorativos (corona, globo, banderines,
flecha, destellos, papel rasgado) pueden ocupar todo el ancho del canvas
incluidos los bordes, porque esos no hace falta que sobrevivan el recorte.

Este script es SOLO para og-image.png (el preview social). La landing viva
(index.html) tiene su propio archivo de estilos/markup con el mismo lenguaje
visual negro/dorado, pero no se toca desde aca.

Requiere: Pillow (ya instalado en esta maquina, version 12.2.0)
Uso: python generate_og_image.py
"""

import math
import random
from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 630

FONT_DIR = r"C:\Windows\Fonts"
FONT_BOLD = FONT_DIR + r"\segoeuib.ttf"    # "Happy" - sans bold redondeada
FONT_REGULAR = FONT_DIR + r"\segoeui.ttf"  # subtitulo corto
FONT_SCRIPT = FONT_DIR + r"\BRUSHSCI.TTF"  # "Birthday" / nombre - script tipo pincel
FONT_EMOJI = FONT_DIR + r"\seguiemj.ttf"

BLACK = (12, 12, 12)
GOLD = (232, 169, 76)       # ~#E8A94C
CREAM = (245, 238, 220)
WHITE = (250, 248, 244)


def lerp_pt(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def torn_strip_polygon(rnd, x_min, x_max, y0, y1, edge="left", n=9):
    """Poligono irregular tipo 'papel rasgado', pegado a un borde del canvas."""
    pts = []
    if edge == "left":
        pts.append((-20, y0))
        for i in range(n + 1):
            t = i / n
            y = y0 + (y1 - y0) * t
            x = x_min + rnd.uniform(0, x_max - x_min)
            pts.append((x, y))
        pts.append((-20, y1))
    else:  # right
        pts.append((W + 20, y0))
        for i in range(n + 1):
            t = i / n
            y = y0 + (y1 - y0) * t
            x = x_max - rnd.uniform(0, x_max - x_min)
            pts.append((x, y))
        pts.append((W + 20, y1))
    return pts


def draw_torn_paper(draw, rnd):
    """Tiras blancas irregulares tipo carton rasgado sobre el borde
    izquierdo, mas un par de acentos en las esquinas."""
    bands = [(-10, 150), (160, 320), (330, 470), (480, 640)]
    for y0, y1 in bands:
        draw.polygon(torn_strip_polygon(rnd, 0, 95, y0, y1, edge="left"), fill=WHITE)
    # acento arriba a la izquierda
    draw.polygon(torn_strip_polygon(rnd, 250, 520, -10, 22, edge="left", n=6), fill=WHITE)
    # acento esquina inferior derecha
    draw.polygon(torn_strip_polygon(rnd, 1120, 1200, 540, 640, edge="right", n=6), fill=WHITE)


def draw_bunting(draw, start_x, end_x, y, count=6, flag_h=76):
    """Banderines blanco/negro con puntos y rayas, colgando de un hilo."""
    xs = [start_x + i * (end_x - start_x) / count for i in range(count + 1)]
    draw.line([(xs[0], y), (xs[-1], y)], fill=WHITE, width=3)
    for i in range(count):
        x0, x1 = xs[i], xs[i + 1]
        mid_top = ((x0 + x1) / 2, y)
        a = (x0 + 4, y)
        b = (x1 - 4, y)
        c = (mid_top[0], y + flag_h)
        if i % 2 == 0:
            draw.polygon([a, b, c], fill=WHITE, outline=BLACK)
            for t in (0.4, 0.68):
                left = lerp_pt(a, c, t)
                right = lerp_pt(b, c, t)
                for frac in (0.35, 0.65):
                    px, py = lerp_pt(left, right, frac)
                    draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=BLACK)
        else:
            draw.polygon([a, b, c], fill=BLACK, outline=WHITE)
            for t in (0.25, 0.5, 0.75):
                left = lerp_pt(a, c, t)
                right = lerp_pt(b, c, t)
                draw.line([left, right], fill=WHITE, width=5)


def draw_crown(draw, cx, cy, cw, ch, color=WHITE, width=5):
    base_y = cy + ch * 0.35
    left_x, right_x = cx - cw / 2, cx + cw / 2
    bl = (left_x, base_y)
    p1 = (left_x + cw * 0.12, cy - ch * 0.5)
    v1 = (cx - cw * 0.18, cy - ch * 0.05)
    p2 = (cx, cy - ch * 0.68)
    v2 = (cx + cw * 0.18, cy - ch * 0.05)
    p3 = (right_x - cw * 0.12, cy - ch * 0.5)
    br = (right_x, base_y)
    draw.line([bl, p1, v1, p2, v2, p3, br], fill=color, width=width, joint="curve")
    draw.line([bl, br], fill=color, width=width)
    for tip in (p1, p2, p3):
        r = 7
        draw.ellipse([tip[0] - r, tip[1] - r, tip[0] + r, tip[1] + r], outline=color, width=3)
    # destellos ("brillo") tipo sketch alrededor de las puntas
    sparkles = [
        (p2[0], p2[1] - 32, 12), (p2[0] - 18, p2[1] - 22, 8), (p2[0] + 20, p2[1] - 22, 8),
        (p1[0] - 20, p1[1] - 4, 9), (p3[0] + 20, p3[1] - 4, 9),
    ]
    for sx, sy, sl in sparkles:
        draw.line([(sx - sl, sy), (sx + sl, sy)], fill=color, width=2)
        draw.line([(sx, sy - sl), (sx, sy + sl)], fill=color, width=2)


def draw_balloon_outline(draw, rnd, cx, cy, w, h, color=GOLD, width=5):
    bbox = [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2]
    draw.ellipse(bbox, outline=color, width=width)
    draw.arc(
        [cx - w * 0.32, cy - h * 0.38, cx + w * 0.02, cy - h * 0.02],
        start=200, end=320, fill=color, width=3,
    )
    knot = w * 0.07
    draw.polygon(
        [(cx - knot, cy + h / 2), (cx + knot, cy + h / 2), (cx, cy + h / 2 + knot * 1.5)],
        fill=color,
    )
    start = (cx, cy + h / 2 + knot * 1.5)
    end = (cx + rnd.choice([-1, 1]) * 24, cy + h / 2 + 140)
    ctrl = (cx + rnd.choice([-1, 1]) * 40, cy + h / 2 + 70)
    pts = []
    for i in range(21):
        t = i / 20
        x = (1 - t) ** 2 * start[0] + 2 * (1 - t) * t * ctrl[0] + t ** 2 * end[0]
        y = (1 - t) ** 2 * start[1] + 2 * (1 - t) * t * ctrl[1] + t ** 2 * end[1]
        pts.append((x, y))
    draw.line(pts, fill=color, width=3)


def draw_spiral_arrow(draw, cx, cy, r0, r1, turns, color=GOLD, width=5):
    pts = []
    steps = 60
    for i in range(steps + 1):
        t = i / steps
        angle = t * turns * 2 * math.pi - math.pi * 0.15
        r = r0 + (r1 - r0) * t
        x = cx + r * math.cos(angle)
        y = cy + r * math.sin(angle)
        pts.append((x, y))
    draw.line(pts, fill=color, width=width, joint="curve")
    (x1, y1), (x0, y0) = pts[-1], pts[-4]
    ang = math.atan2(y1 - y0, x1 - x0)
    al = 22
    left = (x1 - al * math.cos(ang - math.pi / 7), y1 - al * math.sin(ang - math.pi / 7))
    right = (x1 - al * math.cos(ang + math.pi / 7), y1 - al * math.sin(ang + math.pi / 7))
    draw.polygon([pts[-1], left, right], fill=color)


def draw_sparkle(draw, x, y, size, color, width=2):
    """Destello tipo 'sketch' (asterisco de 8 puntas) para rellenar espacios
    vacios del fondo negro, en el mismo lenguaje visual que los brillos de
    la corona."""
    draw.line([(x - size, y), (x + size, y)], fill=color, width=width)
    draw.line([(x, y - size), (x, y + size)], fill=color, width=width)
    d = size * 0.6
    draw.line([(x - d, y - d), (x + d, y + d)], fill=color, width=max(1, width - 1))
    draw.line([(x - d, y + d), (x + d, y - d)], fill=color, width=max(1, width - 1))


def draw_confetti_dash(draw, x, y, length, angle_deg, color, width=3):
    """Trocito de confetti dibujado a mano: una raya corta con angulo,
    en el mismo lenguaje sketch que el resto de los garabatos."""
    rad = math.radians(angle_deg)
    dx, dy = length / 2 * math.cos(rad), length / 2 * math.sin(rad)
    draw.line([(x - dx, y - dy), (x + dx, y + dy)], fill=color, width=width)


def draw_star_outline(draw, cx, cy, r_outer, r_inner, color, width=3, points=5, rotation=-90):
    """Estrella de 5 puntas, solo contorno, estilo sketch."""
    pts = []
    for i in range(points * 2):
        angle = math.radians(rotation) + i * math.pi / points
        r = r_outer if i % 2 == 0 else r_inner
        pts.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))
    pts.append(pts[0])
    draw.line(pts, fill=color, width=width, joint="curve")


def draw_brush_banner_with_name(base_img, cx, cy, name_h, name_text, angle_deg=-2.5):
    """Franja tipo brochazo crema con el nombre en script dorado encima,
    rotada levemente para dar look 'hecho a mano'."""
    name_font = ImageFont.truetype(FONT_SCRIPT, int(name_h * 1.55))
    probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    bbox = probe.textbbox((0, 0), name_text, font=name_font)
    name_w = bbox[2] - bbox[0]

    pad_x, pad_y = 60, 24
    layer_w, layer_h = int(name_w + pad_x * 2), int(name_h + pad_y * 2)
    layer = Image.new("RGBA", (layer_w, layer_h), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)

    rnd = random.Random(3)
    n_blobs = 6
    for i in range(n_blobs):
        t = i / (n_blobs - 1)
        bx = 6 + t * (layer_w - 12)
        by = layer_h / 2 + rnd.uniform(-5, 5)
        bw = layer_w / (n_blobs - 1) * 1.5 + rnd.uniform(-6, 6)
        bh = layer_h * rnd.uniform(0.84, 1.0)
        ld.ellipse([bx - bw / 2, by - bh / 2, bx + bw / 2, by + bh / 2], fill=CREAM)

    ld.text((layer_w / 2, layer_h / 2 - 2), name_text, font=name_font, fill=GOLD, anchor="mm", align="center")

    layer = layer.rotate(angle_deg, resample=Image.BICUBIC, expand=True)
    paste_x = int(cx - layer.width / 2)
    paste_y = int(cy - layer.height / 2)
    base_img.alpha_composite(layer, (paste_x, paste_y))


def main():
    rnd = random.Random(11)
    img = Image.new("RGBA", (W, H), BLACK + (255,))
    draw = ImageDraw.Draw(img)
    center_x = W // 2  # = 600, coincide con el centro de la "zona segura" (285-915)

    draw_torn_paper(draw, rnd)
    draw_bunting(draw, 830, 1195, 18, count=6, flag_h=76)

    # --- Titulo (centrado dentro de la zona segura del compositor de WhatsApp) ---
    happy_font = ImageFont.truetype(FONT_BOLD, 92)
    draw.text((center_x, 122), "Feliz", font=happy_font, fill=CREAM, anchor="mm", align="center")

    birthday_font = ImageFont.truetype(FONT_SCRIPT, 140)
    draw.text((center_x, 268), "Cumpleaños", font=birthday_font, fill=GOLD, anchor="mm", align="center")

    # --- Corona (sketch, arriba a la derecha, debajo de los banderines,
    # fuera de la zona segura porque es decorativa) ---
    draw_crown(draw, 1010, 205, 150, 100, color=WHITE, width=5)

    # --- Globo (contorno dorado, derecha) ---
    draw_balloon_outline(draw, rnd, 1120, 345, 110, 150, color=GOLD, width=5)

    # --- Flecha espiral decorativa (izquierda, fuera de la zona segura) ---
    draw_spiral_arrow(draw, 190, 415, 8, 60, 2.0, color=GOLD, width=5)
    draw_star_outline(draw, 165, 300, 20, 8, GOLD, width=3)

    # --- Destellos + confetti a mano dispersos en las franjas laterales
    # (fuera de la zona segura central, sin pisar titulo/nombre/subtitulo) ---
    sparkle_rnd = random.Random(23)
    side_regions = [
        (110, 260, 60, 150),   # arriba a la izquierda, entre el papel rasgado y "Feliz"
        (930, 1080, 250, 335),  # entre la corona y el globo
        (60, 220, 500, 560),   # abajo a la izquierda, debajo de la flecha
        (950, 1150, 470, 545),  # abajo a la derecha, junto al hilo del globo
    ]
    for rx0, rx1, ry0, ry1 in side_regions:
        for _ in range(4):
            sx = sparkle_rnd.uniform(rx0, rx1)
            sy = sparkle_rnd.uniform(ry0, ry1)
            ssize = sparkle_rnd.uniform(5, 12)
            scolor = sparkle_rnd.choice([GOLD, WHITE])
            draw_sparkle(draw, sx, sy, ssize, scolor, width=2)
        dx = sparkle_rnd.uniform(rx0, rx1)
        dy = sparkle_rnd.uniform(ry0, ry1)
        draw_confetti_dash(
            draw, dx, dy, sparkle_rnd.uniform(14, 24), sparkle_rnd.uniform(0, 180),
            sparkle_rnd.choice([GOLD, WHITE]), width=3,
        )

    # --- Nombre en franja tipo brochazo (centrado en la zona segura) ---
    draw_brush_banner_with_name(img, center_x, 452, 58, "Amelia", angle_deg=-2.5)
    draw = ImageDraw.Draw(img)

    # --- Subtitulo corto, en 2 lineas centradas en la zona segura, con
    # margen inferior real respecto al borde (algunos clientes de WhatsApp
    # recortan el borde de las imagenes de preview segun el aspect ratio
    # que reciben). Mismo texto de og:description / twitter:description. ---
    subtitle_font = ImageFont.truetype(FONT_REGULAR, 29)
    emoji_font_sm = ImageFont.truetype(FONT_EMOJI, 29)
    subtitle_line1 = "Sumaste un año más de aguante."
    subtitle_line2 = "Que lo festejes como se debe "
    draw.text((center_x, 548), subtitle_line1, font=subtitle_font, fill=CREAM, anchor="mm", align="center")

    text_bbox = draw.textbbox((0, 0), subtitle_line2, font=subtitle_font)
    text_w = text_bbox[2] - text_bbox[0]
    emoji_bbox = draw.textbbox((0, 0), "\U0001F942", font=emoji_font_sm, embedded_color=True)
    emoji_w = emoji_bbox[2] - emoji_bbox[0]
    total_w = text_w + emoji_w
    start_x = center_x - total_w / 2
    sub_y2 = 586
    draw.text((start_x, sub_y2), subtitle_line2, font=subtitle_font, fill=CREAM, anchor="lm", align="center")
    draw.text((start_x + text_w, sub_y2), "\U0001F942", font=emoji_font_sm, embedded_color=True, anchor="lm")

    final_img = img.convert("RGB")
    out_path = r"C:\Users\Lucas Sarmiento\Desktop\cumple-amelia\og-image.png"
    final_img.save(out_path, "PNG")
    print("Saved:", out_path, final_img.size)


if __name__ == "__main__":
    main()
