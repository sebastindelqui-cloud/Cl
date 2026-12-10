#!/usr/bin/env python3
"""Genera vídeos verticales 9:16 (1080x1920) de Norrland a partir de guiones.

Cada vídeo es una secuencia de escenas de texto sobre fondos de la paleta de marca,
con fundido entre escenas. Sin voz ni música: se añaden después en Canva/CapCut/TikTok
(voz de IA genérica y música con licencia comercial).

Uso:  python3 generar_videos.py <carpeta_salida>
"""
import subprocess
import sys
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
SCENE_S, FADE_S = 3.2, 0.4

NAVY, OFF, BEIGE, GREEN = "#1B2A41", "#F5F1E8", "#D8C8A8", "#2F4F3E"
INK = {NAVY: OFF, GREEN: OFF, OFF: NAVY, BEIGE: NAVY}

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

STYLES = {  # nombre: (fuente, tamaño, ancho de ajuste en caracteres, espacio después)
    "kicker": (SANS, 38, 40, 40),
    "title": (SERIF_B, 104, 16, 50),
    "big": (SERIF, 84, 20, 40),
    "body": (SERIF, 62, 26, 30),
    "italic": (SERIF_I, 70, 24, 30),
    "small": (SANS, 40, 40, 24),
}


def render_scene(bg, blocks, cta=False):
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    ink = INK[bg]
    # marca superior
    f = ImageFont.truetype(SANS, 30)
    d.text((W / 2, 120), "N O R R L A N D", font=f, fill=ink, anchor="mm")
    d.line([(W / 2 - 60, 160), (W / 2 + 60, 160)], fill=ink, width=2)
    # medir bloque
    laid = []
    for style, text in blocks:
        font_path, size, wrap, gap = STYLES[style]
        font = ImageFont.truetype(font_path, size)
        lines = []
        for para in text.split("\n"):
            lines += textwrap.wrap(para, wrap) or [""]
        laid.append((font, lines, int(size * 1.25), gap))
    total = sum(len(l) * lh + g for _, l, lh, g in laid)
    # zona útil: 260 a 1450 (se deja el tercio inferior libre para subtítulos)
    y = 260 + max(0, (1190 - total) / 2)
    for font, lines, lh, gap in laid:
        for line in lines:
            d.text((W / 2, y + lh / 2), line, font=font, fill=ink, anchor="mm")
            y += lh
        y += gap
    if cta:
        d.rectangle([W / 2 - 220, y + 10, W / 2 + 220, y + 14], fill=ink)
    return img


def make_video(name, scenes, out_dir):
    frames_per = int(SCENE_S * FPS)
    fade = int(FADE_S * FPS)
    imgs = [render_scene(*s) for s in scenes]
    imgs[0].save(out_dir / f"{name}_portada.png")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
           "-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "20",
           "-movflags", "+faststart", str(out_dir / f"{name}.mp4")]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i, im in enumerate(imgs):
        hold = frames_per - (fade if i < len(imgs) - 1 else 0)
        raw = im.tobytes()
        for _ in range(hold):
            p.stdin.write(raw)
        if i < len(imgs) - 1:
            for k in range(fade):
                p.stdin.write(Image.blend(im, imgs[i + 1], (k + 1) / (fade + 1)).tobytes())
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError(f"ffmpeg falló en {name}")


CTA_TAG = ("small", "Lujo discreto escandinavo · original y bajo pedido · Costa Rica")

VIDEOS = {
    "dia01_que_es_grisch": [
        (NAVY, [("big", "En Suecia hay una palabra para el que se viste con plata…"),
                ("italic", "…sin enseñar un solo logo.")]),
        (OFF, [("kicker", "NACIÓ EN ESTOCOLMO"), ("title", "Se llama GRISCH")]),
        (BEIGE, [("kicker", "EL UNIFORME"),
                 ("body", "Camisa oxford\nPolo de piqué\nChinos\nLoafers")]),
        (GREEN, [("big", "No es grunge.\nNo es lujo de logos."), ("italic", "Es lujo discreto.")]),
        (NAVY, [("title", "NORRLAND"), CTA_TAG, ("body", "Seguinos para la guía completa")], True),
    ],
    "dia02_uniforme_calor": [
        (NAVY, [("big", "5 prendas.\nCero logos grandes."), ("italic", "Pensadas para 30 grados.")]),
        (OFF, [("kicker", "1"), ("title", "Polo de piqué")]),
        (BEIGE, [("kicker", "2"), ("title", "Camisa oxford o de lino")]),
        (OFF, [("kicker", "3"), ("title", "Chinos o shorts de algodón")]),
        (BEIGE, [("kicker", "4"), ("title", "Loafer o náutico de cuero")]),
        (GREEN, [("kicker", "5"), ("title", "Quarter-zip ligero"),
                 ("italic", "para la noche en San José")]),
        (NAVY, [("big", "= 15 outfits"), ("body", "Guardalo para tu próxima compra")], True),
    ],
    "dia03_como_saber_si_es_original": [
        (NAVY, [("big", "Si te venden un «original» sin factura…"), ("italic", "desconfiá.")]),
        (OFF, [("kicker", "SEÑAL 1"), ("big", "Costuras parejas y bordado limpio")]),
        (BEIGE, [("kicker", "SEÑAL 2"), ("big", "Etiqueta con composición y origen")]),
        (OFF, [("kicker", "SEÑAL 3"), ("big", "Que te muestren de dónde salió")]),
        (GREEN, [("kicker", "EN NORRLAND"),
                 ("body", "Compramos solo en tiendas oficiales.\nTe mandamos la factura y el número de pedido.")]),
        (NAVY, [("big", "¿Te han vendido un falso?"), ("body", "Contanos en comentarios")], True),
    ],
    "dia04_regalos_lujo_discreto": [
        (NAVY, [("big", "Regalos que dicen «tengo buen gusto»…"),
                ("italic", "…sin decir «gasté un montón».")]),
        (OFF, [("kicker", "1"), ("title", "Tarjetero de cuero")]),
        (BEIGE, [("kicker", "2"), ("title", "Gorra de piqué"), ("italic", "con logo pequeño")]),
        (OFF, [("kicker", "3"), ("title", "Cinturón de cuero liso")]),
        (GREEN, [("big", "Marcas europeas que casi no encontrás en Costa Rica")]),
        (NAVY, [("kicker", "ESCRIBINOS"), ("title", "REGALO"), ("body", "y te cotizamos")], True),
    ],
    "dia05_gant": [
        (NAVY, [("big", "La marca preppy con sede en Estocolmo…"),
                ("italic", "…nació en Estados Unidos.")]),
        (OFF, [("kicker", "LA MARCA"), ("title", "GANT")]),
        (BEIGE, [("kicker", "1949 · NEW HAVEN, EE. UU."), ("big", "Empezó haciendo camisas")]),
        (OFF, [("kicker", "HOY"), ("big", "Sede global en Estocolmo, Suecia")]),
        (GREEN, [("body", "Polo con escudo pequeño\nOxford con cuello abotonado\nChinos")]),
        (NAVY, [("big", "Clásico. Sin ruido."), ("body", "¿Te la traemos? Escribinos")], True),
    ],
    "dia06_cual_usarias": [
        (NAVY, [("big", "Tres polos. Tres estilos."), ("italic", "Solo podés elegir uno.")]),
        (OFF, [("kicker", "1 · EL SUECO-AMERICANO"), ("title", "GANT")]),
        (BEIGE, [("kicker", "2 · EL INGLÉS"), ("title", "Fred Perry")]),
        (OFF, [("kicker", "3 · EL FRANCÉS"), ("title", "Lacoste")]),
        (NAVY, [("kicker", "COMENTÁ"), ("title", "1, 2 o 3")], True),
    ],
    "dia07_playa_guanacaste": [
        (NAVY, [("big", "Así se ve el old money en Guanacaste.")]),
        (OFF, [("kicker", "1"), ("title", "Camisa de lino abierta")]),
        (BEIGE, [("kicker", "2"), ("title", "Shorts de algodón")]),
        (OFF, [("kicker", "3"), ("title", "Náuticos de cuero"), ("italic", "sin medias")]),
        (BEIGE, [("kicker", "4"), ("title", "Gafas clásicas")]),
        (GREEN, [("big", "Fresco. Simple."), ("italic", "Caro sin parecerlo.")]),
        (NAVY, [("title", "NORRLAND"), ("body", "Guardalo para vacaciones")], True),
    ],
}

if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "videos")
    out.mkdir(parents=True, exist_ok=True)
    for name, scenes in VIDEOS.items():
        make_video(name, scenes, out)
        print("ok", name)
