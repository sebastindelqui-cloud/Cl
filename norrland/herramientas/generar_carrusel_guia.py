#!/usr/bin/env python3
"""Carrusel «Guía Grisch» (modo foto de TikTok, 1080x1920), estilo guía minimalista gris.

Formato inspirado en carruseles tipo @closet.de.tt (fondo gris, títulos en minúscula,
prendas como «stickers», «Búscalo como…», cierre «¿dónde comprar?»). No usa sus imágenes.
Las prendas nombradas son del catálogo de Norrland (productos.csv). Los recortes de vídeo
son de @clubowners_ (con permiso, según el fundador) y llevan crédito.

Uso:  python3 generar_carrusel_guia.py <carpeta_salida>
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H = 1080, 1920
BG, INK, SOFT = "#D1D1D1", "#111111", "#3A3A3A"
FOTOS = Path(__file__).resolve().parent.parent / "fotos"
UP = Path("/root/.claude/uploads/7d093f2c-4d10-53cd-9280-c217f8755b7e")
VID = {"v1": UP / "03e5647f-v14044g50000dbt6fffog65rrd552fgg.mp4",
       "v2": UP / "0942137e-v10044g50000dc1l9gvog65ndcd4d4lg.mp4",
       "v3": UP / "d4d3ee79-v10025g50000dbugor7og65gar4suleg.mp4"}
IB = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
IS = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
IR = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
II = "/usr/share/fonts/opentype/inter/Inter-Italic.otf"
CRED = "@clubowners_ (con permiso)"


def f(path, size):
    return ImageFont.truetype(path, size)


def foto(name):
    return Image.open(FOTOS / f"{name}.jpg").convert("RGB")


def frame(t, box=(0.0, 0.45), v="v3"):
    """Fotograma del vídeo de @clubowners_, recortado en vertical (fracciones de alto)."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(VID[v]), "-frames:v", "1",
                          "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True, check=True).stdout
    from io import BytesIO
    im = Image.open(BytesIO(raw)).convert("RGB")
    return im.crop((0, int(im.height * box[0]), im.width, int(im.height * box[1])))


def sticker(img, size, angle=0):
    """Foto con esquinas redondeadas, borde blanco y sombra, como sticker."""
    im = ImageOps.fit(img, size, Image.LANCZOS)
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, *size], radius=28, fill=255)
    pad = 12
    out = Image.new("RGBA", (size[0] + 2 * pad, size[1] + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle([0, 0, out.width - 1, out.height - 1], radius=36, fill="white")
    out.paste(im, (pad, pad), mask)
    sh = Image.new("RGBA", (out.width + 80, out.height + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([40, 52, out.width + 40, out.height + 52], radius=36, fill=(0, 0, 0, 90))
    sh = sh.filter(ImageFilter.GaussianBlur(16))
    sh.paste(out, (40, 40), out)
    return sh.rotate(angle, expand=True, resample=Image.BICUBIC)


def put(canvas, st, xy):
    canvas.paste(st, xy, st)


def base():
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.text((W - 40, H - 120), "@norrlandstore", font=f(IS, 34), fill="white", anchor="rm")
    return im, d


def items(d, x, y, rows, width=40):
    """Lista «Prenda / Búscalo en Norrland: …»."""
    import textwrap
    for title, sub in rows:
        d.text((x, y), title, font=f(IB, 40), fill=INK)
        y += 54
        for line in textwrap.wrap(sub, width):
            d.text((x, y), line, font=f(II, 34), fill=SOFT)
            y += 44
        y += 30
    return y


def credit(d, xy):
    d.text(xy, CRED, font=f(IR, 26), fill=SOFT, anchor="mm")


def s1():
    im, d = base()
    d.text((W / 2, 330), "grisch", font=f(IB, 110), fill=INK, anchor="mm")
    d.text((W / 2, 460), "el estilo de estocolmo", font=f(IB, 64), fill=INK, anchor="mm")
    d.polygon([(0, 720), (470, 720), (470, 640), (640, 800), (470, 960), (470, 880), (0, 880)], fill="#F8F5EA")
    d.text((250, 800), "¿Qué es?", font=f(IR, 64), fill=INK, anchor="mm")
    put(im, sticker(frame(3.4, (0.0, 0.58)), (330, 470), -4), (690, 560))
    credit(d, (860, 1095))
    cols = [("OLD MONEY", "muy formal"), ("STREETWEAR", "logos y oversize"), ("GRISCH", "el punto medio")]
    for k, (t, s) in enumerate(cols):
        cx = 180 + k * 360
        d.text((cx, 1160), t, font=f(IB, 40), fill=INK, anchor="mm")
        d.text((cx, 1215), s, font=f(II, 34), fill=SOFT, anchor="mm")
        r = 95
        col = "#2F4F3E" if t == "GRISCH" else "#9A9A9A"
        d.ellipse([cx - r, 1300, cx + r, 1300 + 2 * r], fill=col)
        d.text((cx, 1300 + r), "✓" if t == "GRISCH" else "×", font=f(IB, 110), fill="white", anchor="mm")
    return im


def s2():
    im, d = base()
    d.text((W / 2, 330), "grisch", font=f(IB, 110), fill=INK, anchor="mm")
    d.text((W / 2, 450), "¿qué es?", font=f(IB, 90), fill=INK, anchor="mm")
    import textwrap
    txt = ("Nació en Estocolmo y está entre el old money y el new money. Mezcla prendas "
           "clásicas con un toque relajado: básicos de buena calidad, logos pequeños, "
           "colores neutros y cuero. Te ves caro sin que parezca que lo intentaste.")
    y = 600
    for line in textwrap.wrap(txt, 40):
        d.text((60, y), line, font=f(IS, 42), fill=INK)
        y += 58
    put(im, sticker(frame(7.4, (0.0, 0.58)), (430, 560), -3), (40, y + 60))
    credit(d, (300, y + 720))
    put(im, sticker(frame(0.3, (0.0, 0.45), "v1"), (400, 560), 3), (560, y + 80))
    return im


def s3():
    im, d = base()
    d.text((W / 2, 300), "¿qué prendas usar?", font=f(IB, 80), fill=INK, anchor="mm")
    d.text((50, 460), "arriba", font=f(IB, 80), fill=INK)
    items(d, 50, 600, [
        ("Polo de piqué", "En Norrland: Lacoste L.12.12, GANT Shield, Fred Perry M3600"),
        ("Quarter-zip de punto", "En Norrland: Polo Ralph Lauren cable-knit, Morris Jake"),
        ("Camisa oxford", "En Norrland: GANT Oxford, Morris Oxford Button Down"),
        ("Chaleco acolchado", "En Norrland: Moncler gilet"),
    ], width=34)
    put(im, sticker(frame(24.4, (0.0, 0.5), "v1"), (330, 440), 4), (640, 560))
    put(im, sticker(frame(9.6, (0.0, 0.5), "v2"), (330, 440), -5), (640, 1120))
    credit(d, (820, 1690))
    return im


def s4():
    im, d = base()
    d.text((W / 2, 300), "¿qué prendas usar?", font=f(IB, 80), fill=INK, anchor="mm")
    d.text((50, 460), "pantalones", font=f(IB, 80), fill=INK)
    items(d, 50, 600, [
        ("Chinos de corte recto", "En Norrland: GANT Classic Chinos"),
        ("Jeans rectos, lavado medio", "En Norrland: Edwin ED-80, Nudie Lean Dean"),
        ("Shorts de algodón (para el calor)", "En Norrland: GANT Chino Shorts"),
    ], width=34)
    put(im, sticker(frame(10.4, (0.0, 0.58)), (430, 560), -3), (490, 1020))
    credit(d, (740, 1700))
    return im


def s5():
    im, d = base()
    d.text((50, 360), "calzado", font=f(IB, 90), fill=INK)
    items(d, 50, 520, [
        ("Tenis de perfil bajo", "Axel Arigato Clean 90, Common Projects Achilles, Golden Goose Super-Star"),
        ("Loafers", "G.H. Bass Weejuns, Cole Haan Pinch Penny"),
        ("Náuticos (para la playa)", "Sebago Docksides"),
    ], width=40)
    put(im, sticker(frame(14.4, (0.68, 0.95)), (520, 340), 3), (480, 1180))
    credit(d, (760, 1610))
    return im


def s6():
    im, d = base()
    d.text((50, 360), "accesorios", font=f(IB, 90), fill=INK)
    items(d, 50, 520, [
        ("Reloj de acero", "Tissot PRX"),
        ("Gafas clásicas", "Ray-Ban Wayfarer o Clubmaster"),
        ("Cinturón de cuero", "GANT o Hermès H"),
        ("Gorra o flat cap", "Fred Perry, Kangol Tropic 504"),
    ], width=40)
    put(im, sticker(frame(14.4, (0.0, 0.58)), (300, 400), -4), (690, 470))
    put(im, sticker(frame(32.4, (0.05, 0.6), "v2"), (330, 300), 3), (90, 1270))
    put(im, sticker(frame(11.0, (0.0, 0.55), "v2"), (330, 300), -3), (600, 1250))
    credit(d, (W / 2, 1640))
    return im


def s7():
    im, d = base()
    d.text((50, 360), "inspo", font=f(IB, 90), fill=INK)
    shots = [(3.4, (0.0, 0.58)), (7.4, (0.0, 0.58)), (10.4, (0.0, 0.58)), (14.4, (0.0, 0.58))]
    for k, (t, box) in enumerate(shots):
        x, y = 60 + (k % 2) * 490, 520 + (k // 2) * 560
        put(im, sticker(frame(t, box), (440, 500), [-2, 2, 2, -2][k]), (x, y))
    credit(d, (W / 2, 1680))
    return im


def s8():
    im, d = base()
    d.text((50, 560), "¿dónde comprar?", font=f(IB, 84), fill=INK)
    d.text((50, 680), "En Norrland: originales, bajo pedido", font=f(IS, 46), fill=INK)
    d.text((50, 745), "y con factura de la tienda oficial.", font=f(IS, 46), fill=INK)
    d.text((W / 2, 900), "Escribinos por DM y te cotizamos", font=f(IS, 46), fill=INK, anchor="mm")
    d.ellipse([W / 2 - 190, 990, W / 2 + 190, 1370], fill="#1B2A41")
    d.text((W / 2, 1180), "NORRLAND", font=f(IB, 64), fill="#F5F1E8", anchor="mm")
    d.text((W / 2, 1460), "seguinos para más guías", font=f(IS, 40), fill=INK, anchor="mm")
    d.text((W / 2, 1520), "@norrlandstore · Costa Rica", font=f(IB, 40), fill=INK, anchor="mm")
    return im


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "carrusel_guia")
    out.mkdir(parents=True, exist_ok=True)
    for k, fn in enumerate([s1, s2, s3, s4, s5, s6, s7, s8], 1):
        fn().save(out / f"{k:02d}.png")
    print("ok", out)
