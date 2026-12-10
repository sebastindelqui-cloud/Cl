#!/usr/bin/env python3
"""Ejemplos de los formatos elegidos en formatos_tiktok.md (F1–F7).

Reutiliza la paleta y el motor de generar_videos.py y añade tres plantillas:
pantalla dividida (esto o aquello), tier list acumulativo y carrusel 4:5.
Sin voz ni música: se añaden al editar.

Uso:  python3 generar_formatos.py <carpeta_salida>
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import generar_videos as gv
from generar_videos import (BEIGE, GREEN, INK, NAVY, OFF, SANS, SERIF, SERIF_B,
                            SERIF_I, W, H, CTA_TAG, render_scene)


def _brand(d, ink, y=120):
    d.text((W / 2, y), "N O R R L A N D", font=ImageFont.truetype(SANS, 30), fill=ink, anchor="mm")
    d.line([(W / 2 - 60, y + 40), (W / 2 + 60, y + 40)], fill=ink, width=2)


def _wrapped(d, cx, cy, text, font, ink, width_chars, lh):
    import textwrap
    lines = textwrap.wrap(text, width_chars)
    y = cy - (len(lines) - 1) * lh / 2
    for line in lines:
        d.text((cx, y), line, font=font, fill=ink, anchor="mm")
        y += lh


def render_split(question, a, b):
    """Pantalla dividida: pregunta arriba, opción A (navy) y B (beige)."""
    img = Image.new("RGB", (W, H), OFF)
    d = ImageDraw.Draw(img)
    _brand(d, NAVY)
    _wrapped(d, W / 2, 330, question, ImageFont.truetype(SERIF, 70), NAVY, 24, 88)
    top, bottom = 480, 1450
    mid = (top + bottom) / 2
    for (label, name, note), (y0, y1), bg in (
            (a, (top, mid - 8), NAVY), (b, (mid + 8, bottom), BEIGE)):
        d.rectangle([60, y0, W - 60, y1], fill=bg)
        ink = INK[bg]
        cy = (y0 + y1) / 2
        d.text((W / 2, cy - 110), label, font=ImageFont.truetype(SANS, 44), fill=ink, anchor="mm")
        _wrapped(d, W / 2, cy + 5, name, ImageFont.truetype(SERIF_B, 88), ink, 18, 100)
        d.text((W / 2, cy + 120), note, font=ImageFont.truetype(SERIF_I, 54), fill=ink, anchor="mm")
    return img


TIERS = [("S", "Discreto", GREEN), ("A", "Elegante", NAVY), ("B", "Se nota", BEIGE), ("C", "Ruido", "#8A3B2E")]


def render_tier(placed, title="¿Qué tan discreto es tu logo?"):
    """Tier list: `placed` es una lista de (tier, texto) ya colocados."""
    img = Image.new("RGB", (W, H), OFF)
    d = ImageDraw.Draw(img)
    _brand(d, NAVY)
    _wrapped(d, W / 2, 300, title, ImageFont.truetype(SERIF_B, 76), NAVY, 22, 90)
    y, row_h = 420, 250
    item_f = ImageFont.truetype(SERIF, 50)
    for tier, label, color in TIERS:
        d.rectangle([60, y, 260, y + row_h - 16], fill=color)
        ink = OFF if color != BEIGE else NAVY
        d.text((160, y + 90), tier, font=ImageFont.truetype(SERIF_B, 110), fill=ink, anchor="mm")
        d.text((160, y + 180), label, font=ImageFont.truetype(SANS, 30), fill=ink, anchor="mm")
        d.rectangle([276, y, W - 60, y + row_h - 16], outline=NAVY, width=3)
        items = [t for k, t in placed if k == tier]
        iy = y + (row_h - 16) / 2 - (len(items) - 1) * 34
        for it in items:
            d.text((300, iy), it, font=item_f, fill=NAVY, anchor="lm")
            iy += 68
        y += row_h
    return img


def video(name, frames, out, scene_s):
    """frames: lista de imágenes PIL o tuplas para render_scene."""
    gv.SCENE_S = scene_s
    orig = gv.render_scene
    gv.render_scene = lambda *s: s[0] if isinstance(s[0], Image.Image) else orig(*s)
    try:
        gv.make_video(name, [f if isinstance(f, tuple) else (f,) for f in frames], out)
    finally:
        gv.render_scene = orig
    print("ok", name)


FMT = {
    "f1_grisch_101": (2.8, [
        (NAVY, [("kicker", "GUÍA RÁPIDA"), ("title", "Grisch 101"),
                ("italic", "5 reglas del estilo sueco")]),
        (OFF, [("kicker", "REGLA 1"), ("big", "Colores neutros"),
               ("body", "Navy, beige, blanco y verde")]),
        (BEIGE, [("kicker", "REGLA 2"), ("big", "Logo pequeño o ninguno")]),
        (OFF, [("kicker", "REGLA 3"), ("big", "Calce a tu medida"),
               ("body", "Nada oversized")]),
        (BEIGE, [("kicker", "REGLA 4"), ("big", "Cuero en los pies y en la cintura")]),
        (OFF, [("kicker", "REGLA 5"), ("big", "Un reloj sencillo"), ("body", "y nada más")]),
        (NAVY, [("big", "¿Cuál regla rompés más?"), ("body", "Comentá el número"), CTA_TAG], True),
    ]),
    "f2_receta_cena_fin_de_ano": (2.8, [
        (NAVY, [("kicker", "RECETA DE OUTFIT"), ("big", "Cena del 31 de diciembre"),
                ("italic", "sin verte disfrazado")]),
        (OFF, [("kicker", "1 · ARRIBA"), ("title", "Oxford celeste")]),
        (BEIGE, [("kicker", "2 · ABAJO"), ("title", "Chinos beige")]),
        (OFF, [("kicker", "3 · PIES"), ("title", "Loafer de gamuza café")]),
        (BEIGE, [("kicker", "4 · DETALLE"), ("title", "Cinturón del mismo cuero")]),
        (GREEN, [("kicker", "5 · TOQUE FINAL"), ("title", "Reloj de acero")]),
        (NAVY, [("big", "Guardalo para el 31"), ("body", "¿Te falta una pieza? Escribinos"),
                CTA_TAG], True),
    ]),
    "f3_dato_quarter_zip": (3.0, [
        (NAVY, [("big", "La prenda #1 del mundo a finales de 2025…"), ("italic", "…fue un suéter.")]),
        (OFF, [("kicker", "POLO RALPH LAUREN"), ("title", "Quarter-zip de punto trenzado")]),
        (BEIGE, [("title", "+75 %"), ("body", "de demanda en un trimestre"),
                 ("small", "Fuente: Lyst Index Q4-2025")]),
        (OFF, [("kicker", "¿POR QUÉ?"), ("body", "Va con oxford, con polo o solo.\nDe día o de noche.")]),
        (GREEN, [("big", "En Costa Rica:"), ("italic", "ideal para las noches frescas de diciembre")]),
        (NAVY, [("kicker", "ESCRIBINOS"), ("title", "QUARTER"), ("body", "y te cotizamos el original")], True),
    ]),
    "f4_esto_o_aquello": (3.0, [
        (NAVY, [("big", "3 decisiones de estilo."), ("italic", "Sin pensarlo mucho.")]),
        render_split("¿Con qué zapato vas a la playa?", ("A", "Loafer", "de gamuza"), ("B", "Náutico", "de cuero")),
        render_split("¿Qué camisa para el calor?", ("A", "Oxford", "algodón"), ("B", "Lino", "cuello abierto")),
        render_split("¿Qué usás en la noche?", ("A", "Quarter-zip", "de punto"), ("B", "Suéter", "cuello redondo")),
        (NAVY, [("kicker", "COMENTÁ TUS 3"), ("title", "A A B"), ("body", "y te decimos tu estilo")], True),
    ]),
    "f5_tier_list_logos": (2.6, [
        (NAVY, [("big", "Tier list:"), ("italic", "¿qué tan discreto es tu logo?")]),
        render_tier([]),
        render_tier([("S", "Sin logo")]),
        render_tier([("S", "Sin logo"), ("A", "Bordado pequeño")]),
        render_tier([("S", "Sin logo"), ("A", "Bordado pequeño"), ("B", "Logo mediano")]),
        render_tier([("S", "Sin logo"), ("A", "Bordado pequeño"), ("B", "Logo mediano"),
                     ("C", "Logo gigante en el pecho")]),
        render_tier([("S", "Sin logo"), ("A", "Bordado pequeño"), ("B", "Logo mediano"),
                     ("C", "Logo gigante en el pecho"), ("C", "Logo en toda la prenda")]),
        (NAVY, [("big", "¿En qué fila está tu clóset?"), ("body", "Comentá S, A, B o C"), CTA_TAG], True),
    ]),
    "f6_mito_realidad": (3.0, [
        (NAVY, [("kicker", "MITO O REALIDAD"), ("big", "3 cosas que te dijeron del old money")]),
        (OFF, [("kicker", "MITO"), ("big", "«Grisch es lo mismo que grunge»")]),
        (GREEN, [("kicker", "REALIDAD"), ("body", "Grisch viene de Estocolmo y es preppy: oxford, polo, chinos.")]),
        (OFF, [("kicker", "MITO"), ("big", "«Para verte caro, necesitás logos grandes»")]),
        (GREEN, [("kicker", "REALIDAD"), ("body", "Lo que se nota es el calce, la tela y el cuero.")]),
        (OFF, [("kicker", "MITO"), ("big", "«Un original no se puede comprobar»")]),
        (GREEN, [("kicker", "REALIDAD"), ("body", "Si sale de una tienda oficial, hay factura y número de pedido.")]),
        (NAVY, [("big", "¿Cuál te creíste?"), ("body", "Seguinos para más"), CTA_TAG], True),
    ]),
}

CAROUSEL = [  # 1080x1350 (4:5), sirve para Instagram y modo foto de TikTok
    (NAVY, [("kicker", "DESLIZÁ →"), ("title", "5 errores"), ("italic", "que te alejan del old money")]),
    (OFF, [("kicker", "ERROR 1"), ("big", "Logos gigantes"), ("body", "El lujo discreto no grita la marca.")]),
    (BEIGE, [("kicker", "ERROR 2"), ("big", "Ropa demasiado grande"), ("body", "El calce lo es todo.")]),
    (OFF, [("kicker", "ERROR 3"), ("big", "Medias deportivas con loafers"), ("body", "Mejor sin medias o invisibles.")]),
    (BEIGE, [("kicker", "ERROR 4"), ("big", "Más de 3 colores"), ("body", "Neutros: navy, beige, blanco, verde.")]),
    (OFF, [("kicker", "ERROR 5"), ("big", "Comprar «réplicas»"), ("body", "Se nota. Y no hay factura.")]),
    (NAVY, [("title", "NORRLAND"), CTA_TAG, ("body", "Guardalo y mandáselo a un amigo")], True),
]


def carousel_slide(bg, blocks, cta=False):
    full = render_scene(bg, blocks, cta)  # 1080x1920; el texto está centrado en 260–1450
    slide = full.crop((0, 170, W, 170 + 1350))
    d = ImageDraw.Draw(slide)
    _brand(d, INK[bg], y=50)
    return slide


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "formatos")
    out.mkdir(parents=True, exist_ok=True)
    for name, (secs, frames) in FMT.items():
        video(name, frames, out, secs)
    cdir = out / "carrusel_5_errores"
    cdir.mkdir(exist_ok=True)
    for i, s in enumerate(CAROUSEL, 1):
        carousel_slide(*s).save(cdir / f"{i:02d}.png")
    print("ok carrusel", len(CAROUSEL))
