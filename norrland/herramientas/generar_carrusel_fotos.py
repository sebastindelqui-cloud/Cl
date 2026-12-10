#!/usr/bin/env python3
"""Carrusel de fotos «El look Grisch» para Instagram/TikTok (1080x1350, 4:5), estilo editorial.

Fotos: fotogramas de los vídeos de @clubowners_ (con permiso, según el fundador), recortados para
no mostrar sus subtítulos. Cada foto lleva crédito. Las prendas «En Norrland» salen de productos.csv.

Uso:  python3 generar_carrusel_fotos.py <carpeta_salida> [--tiktok]
      --tiktok: 1080x1920; el diseño 4:5 se coloca arriba y deja libre la franja inferior
      que TikTok tapa con la descripción y los botones.
"""
import subprocess
import sys
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H = 1080, 1350
TT_H, TT_Y = 1920, 150  # versión TikTok: alto total y margen superior
BG, INK, SOFT, NAVY = "#EFEBE4", "#141414", "#6B6760", "#1B2A41"
UP = Path("/root/.claude/uploads/7d093f2c-4d10-53cd-9280-c217f8755b7e")
VID = {"v1": UP / "03e5647f-v14044g50000dbt6fffog65rrd552fgg.mp4",
       "v2": UP / "0942137e-v10044g50000dc1l9gvog65ndcd4d4lg.mp4",
       "v3": UP / "d4d3ee79-v10025g50000dbugor7og65gar4suleg.mp4"}
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
IB = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
IS = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
IR = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
CRED = "Foto: @clubowners_ (con permiso)"

# (vídeo, segundo, caja x0,y0,x1,y1 en fracciones, título, consejo, En Norrland)
LOOKS = [
    ("v1", 24.4, (0.0, 0.0, 1.0, 0.45), "Polo de piqué",
     "Color sólido, logo pequeño, bien ajustado al cuerpo.",
     "Lacoste L.12.12 · GANT Shield · Fred Perry M3600"),
    ("v1", 23.4, (0.1, 0.04, 0.9, 0.46), "Suéter sobre los hombros",
     "El gesto más Grisch: sobre una camisa o un polo blanco.",
     "Polo Ralph Lauren cable-knit · Lyle & Scott merino"),
    ("v2", 12.0, (0.0, 0.0, 1.0, 0.52), "Chaleco acolchado",
     "Sobre un punto oscuro. Azul marino o negro, nunca chillón.",
     "Moncler gilet (bajo pedido)"),
    ("v3", 4.0, (0.24, 0.12, 1.0, 0.58), "Chaqueta y jeans rectos",
     "Lavado medio, corte recto, nada roto ni gigante.",
     "Edwin ED-80 · Nudie Lean Dean · Fred Perry Harrington"),
    ("v2", 33.4, (0.0, 0.02, 1.0, 0.56), "Polo oscuro + gafas clásicas",
     "Azul marino de pies a cabeza y unas gafas de toda la vida.",
     "Peak Performance Original Polo · Ray-Ban Wayfarer"),
    ("v3", 16.4, (0.0, 0.0, 1.0, 0.56), "Tenis de perfil bajo",
     "Blancos, de piel, limpios. O cámbialos por loafers.",
     "Common Projects Achilles · Axel Arigato Clean 90 · Bass Weejuns"),
]


def font(path, size):
    return ImageFont.truetype(path, size)


def frame(v, t, box):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(VID[v]), "-frames:v", "1",
                          "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True, check=True).stdout
    im = Image.open(BytesIO(raw)).convert("RGB")
    x0, y0, x1, y1 = box
    return im.crop((int(im.width * x0), int(im.height * y0), int(im.width * x1), int(im.height * y1)))


def fit(img, size):
    out = ImageOps.fit(img, size, Image.LANCZOS, centering=(0.5, 0.35))
    return out.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))


def header(d, idx):
    d.text((60, 52), "NORRLAND", font=font(IB, 28), fill=INK)
    if idx:
        d.text((W - 60, 52), idx, font=font(IS, 28), fill=SOFT, anchor="ra")


def footer(d):
    d.text((W - 60, H - 48), "@norrlandstore", font=font(IS, 26), fill=SOFT, anchor="rd")


def portada(fotos):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    header(d, "")
    g, cw, ch = 16, 470, 420
    x0 = (W - 2 * cw - g) // 2
    for k, ph in enumerate(fotos[:4]):
        im.paste(fit(ph, (cw, ch)), (x0 + (k % 2) * (cw + g), 120 + (k // 2) * (ch + g)))
    d.text((60, 1000), "El look", font=font(SERIF, 96), fill=INK)
    d.text((60, 1095), "Grisch", font=font(SERIF_I, 120), fill=NAVY)
    d.text((W - 60, 1210), "6 fotos para copiarlo  →", font=font(IS, 34), fill=INK, anchor="ra")
    d.text((60, H - 48), CRED, font=font(IR, 22), fill=SOFT, anchor="ld")
    return im


def look(n, total, ph, title, tip, norr):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    header(d, f"{n:02d} / {total:02d}")
    im.paste(fit(ph, (960, 860)), (60, 110))
    d.text((60, 985), CRED, font=font(IR, 22), fill=SOFT)
    d.text((60, 1030), title, font=font(SERIF, 70), fill=INK)
    d.text((60, 1122), tip, font=font(IR, 32), fill=INK)
    d.rectangle([60, 1186, 72, 1240], fill=NAVY)
    d.text((92, 1188), "En Norrland", font=font(IB, 26), fill=NAVY)
    d.text((92, 1220), norr, font=font(IR, 26), fill=INK)
    footer(d)
    return im


def cierre():
    im = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(im)
    d.text((60, 52), "NORRLAND", font=font(IB, 28), fill="white")
    d.text((60, 330), "¿Cuál te", font=font(SERIF, 104), fill="white")
    d.text((60, 445), "pones primero?", font=font(SERIF_I, 104), fill="#D8C9A3")
    d.text((60, 610), "Comenta el número (01–06).", font=font(IS, 40), fill="white")
    y = 800
    for line in ["Ropa original, con factura", "Bajo pedido a tiendas oficiales",
                 "Entrega en Costa Rica"]:
        d.text((60, y), "—  " + line, font=font(IR, 36), fill="white")
        y += 62
    d.rounded_rectangle([60, 1100, 560, 1190], radius=45, outline="white", width=3)
    d.text((310, 1145), "@norrlandstore", font=font(IB, 38), fill="white", anchor="mm")
    d.text((60, H - 48), "Guárdalo para tu próxima compra", font=font(IR, 26), fill="#B9C2CF", anchor="ld")
    return im


def main(out, tiktok=False):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    fotos = [frame(v, t, box) for v, t, box, *_ in LOOKS]
    slides = [portada([fotos[0], fotos[2], fotos[4], fotos[5]])]
    for n, (ph, (_, _, _, title, tip, norr)) in enumerate(zip(fotos, LOOKS), 1):
        slides.append(look(n, len(LOOKS), ph, title, tip, norr))
    slides.append(cierre())
    for k, s in enumerate(slides, 1):
        if tiktok:
            tall = Image.new("RGB", (W, TT_H), s.getpixel((5, 5)))
            tall.paste(s, (0, TT_Y))
            s = tall
        s.save(out / f"{k:02d}.png")
    print(f"ok {len(slides)} slides en {out}")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--tiktok"]
    main(args[0] if args else "carrusel_fotos", "--tiktok" in sys.argv)
