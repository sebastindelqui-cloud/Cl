#!/usr/bin/env python3
"""Catálogo de Norrland (páginas 1080x1350 en PNG + un PDF para WhatsApp o mensajes directos).

Lee productos.csv. No muestra precios: el precio final en colones depende del courier y de los
impuestos, que todavía están POR VERIFICAR, así que se cotiza caso por caso.
Excluye Goyard y Hermès mientras no haya un canal oficial verificable (regla 3; decisiones.md).
Fotos: las oficiales de cada marca (fotos/marcas/catalogo/, fuentes en fuentes.tsv); el
fundador indicó que las marcas dieron permiso. Sin foto, la tarjeta muestra la marca.
Estilo del logo: fondo gris claro, NORRLAND espaciado en serif (Cormorant Garamond, licencia OFL).

Uso:  python3 generar_catalogo.py <carpeta_salida>
"""
import csv
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "marca" / "fuentes"
W, H = 1080, 1350
BG, INK, SOFT, LINE = "#E1E1E2", "#2B2B2B", "#77777A", "#C4C4C7"
INTER = "/usr/share/fonts/opentype/inter/Inter-{}.otf"
EXCLUIR = {"Goyard", "Hermès"}
# Fuera del catálogo hasta tener foto de un canal oficial (fila de productos.csv: motivo).
SIN_FOTO = {
    10: "Peak Performance: la tienda oficial bloquea descargas y ningún minorista revisado lo tiene",
    29: "Peak Performance: igual que el anterior",
    19: "Tommy Hilfiger: la tienda oficial bloquea descargas",
    33: "Tod's: la tienda oficial bloquea descargas",
    43: "Fred Perry gorra: la tienda oficial bloquea descargas",
    27: "Fred Perry Harrington: agotado en Care of Carl; la tienda oficial bloquea descargas",
    22: "Morris Douglas lino: agotado en Care of Carl y en la tienda oficial",
    41: "GANT tarjetero: no está a la venta en gant.com (solo dentro del set de regalo)",
}
# Nombre que se muestra cuando la foto es de la versión vigente más cercana del mismo modelo.
NOMBRE = {
    6: "Half Zip de merino (John Merino)",
    7: "Hertford Cable Half Zip",
    17: "Chaleco de plumas Contrin",
    25: "Bowman Logo Polo",
    15: "Slim Fit Piqué Polo",
    13: "ED-80 Slim Tapered (Kaihara stretch)",
}
FECHA = "Diciembre 2026"

CATEGORIAS = [  # (título, subtítulo, prefijos de categoria_prenda)
    ("Polos", "Piqué, logo pequeño, corte a la medida", ["Polo"]),
    ("Media cremallera", "Quarter-zip y half-zip de punto", ["Quarter-zip"]),
    ("Camisas", "Oxford y lino", ["Camisa"]),
    ("Pantalones", "Jeans rectos, chinos y shorts", ["Jeans", "Chinos", "Shorts"]),
    ("Chaquetas y chalecos", "Para el frío o el viaje", ["Chaqueta", "Chaleco"]),
    ("Calzado", "Tenis de perfil bajo, loafers y náuticos", ["Calzado"]),
    ("Accesorios", "Relojes, gafas, cinturones y gorras", ["Accesorio"]),
]


def serif(size, weight="Regular", italic=False):
    f = ImageFont.truetype(str(FONTS / ("CormorantGaramond-Italic.ttf" if italic else "CormorantGaramond.ttf")), size)
    f.set_variation_by_axes([{"Light": 300, "Regular": 400, "Medium": 500, "SemiBold": 600, "Bold": 700}[weight]])
    return f


def sans(size, weight="Regular"):
    return ImageFont.truetype(INTER.format(weight), size)


def spaced(d, xy, text, font, fill, gap, anchor="m"):
    """Texto con espaciado entre letras, como el logo. anchor 'm' = centrado, 'l' = izquierda."""
    widths = [d.textlength(c, font=font) for c in text]
    total = sum(widths) + gap * (len(text) - 1)
    x = xy[0] - total / 2 if anchor == "m" else xy[0]
    for c, w in zip(text, widths):
        d.text((x, xy[1]), c, font=font, fill=fill, anchor="lm")
        x += w + gap
    return total


def page(n=None):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    spaced(d, (80, 70), "NORRLAND", serif(30, "Medium"), INK, 9, anchor="l")
    if n:
        d.text((W - 80, 70), str(n), font=sans(22), fill=SOFT, anchor="rm")
    d.text((80, H - 64), "@norrlandstore", font=sans(22), fill=SOFT, anchor="lm")
    d.text((W - 80, H - 64), "Originales · bajo pedido · Costa Rica", font=sans(22), fill=SOFT, anchor="rm")
    return im, d


def portada():
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    spaced(d, (W / 2, 600), "NORRLAND", serif(104), INK, 34)
    d.line([(W / 2 - 60, 700), (W / 2 + 60, 700)], fill=SOFT, width=1)
    d.text((W / 2, 760), "Catálogo", font=serif(54, italic=True), fill=INK, anchor="mm")
    d.text((W / 2, 830), FECHA, font=sans(24), fill=SOFT, anchor="mm")
    spaced(d, (W / 2, H - 110), "ESTILO DE ESTOCOLMO · ROPA ORIGINAL", sans(20, "Medium"), SOFT, 4)
    return im


def como_funciona(n):
    im, d = page(n)
    d.text((80, 230), "Cómo", font=serif(92), fill=INK)
    d.text((80, 330), "funciona", font=serif(92, italic=True), fill=INK)
    pasos = [
        ("Elige", "Escoge la prenda en este catálogo y mándanos un mensaje con la talla y el color."),
        ("Cotizamos", "Te damos el precio final en colones, con envío e impuestos incluidos, y el plazo de entrega."),
        ("Pagas", "Si te convence, pagas el 100 % por adelantado."),
        ("Compramos", "La compramos en la tienda oficial de la marca y te la entregamos en Costa Rica con el comprobante de compra."),
    ]
    y = 540
    for k, (t, txt) in enumerate(pasos, 1):
        d.text((80, y), f"0{k}", font=serif(44, "Medium"), fill=SOFT)
        d.text((190, y + 2), t, font=sans(30, "SemiBold"), fill=INK)
        lines = wrap(d, txt, sans(27), 780)
        for j, line in enumerate(lines):
            d.text((190, y + 52 + j * 38), line, font=sans(27), fill=INK)
        y += 70 + 38 * len(lines) + 40
    return im


def wrap(d, text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if d.textlength(test, font=font) <= width:
            cur = test
        else:
            lines.append(cur)
            cur = w
    return lines + [cur]


FOTOS = ROOT / "fotos" / "marcas" / "catalogo"  # fotos oficiales, nombre = fila de productos.csv


def recortar_borde(im, tol=12):
    """Quita el marco liso alrededor de la foto (por ejemplo, el borde blanco de Edwin)."""
    from PIL import ImageChops
    bg = Image.new("RGB", im.size, im.getpixel((0, 0)))
    diff = ImageChops.difference(im, bg).convert("L").point(lambda v: 255 if v > tol else 0)
    box = diff.getbbox()
    if not box:
        return im
    w, h = box[2] - box[0], box[3] - box[1]
    # Solo si el marco es claramente un borde (otro color de fondo dentro), no la prenda.
    inner = im.crop(box)
    if inner.getpixel((2, 2)) != im.getpixel((0, 0)) and w * h < 0.95 * im.width * im.height and \
            sum(abs(a - b) for a, b in zip(inner.getpixel((2, 2)), im.getpixel((0, 0)))) > 3 * tol:
        return inner
    return im


def foto_producto(idx):
    for ext in (".jpg", ".png"):
        p = FOTOS / f"{idx:02d}{ext}"
        if p.exists():
            im = Image.open(p).convert("RGBA")
            white = Image.new("RGBA", im.size, "white")
            im = Image.alpha_composite(white, im).convert("RGB")
            return recortar_borde(im)
    return None


def tarjeta(marca, modelo, idx, size):
    """Tarjeta de producto: foto oficial (contenida, sin recortar) o marcador con la marca."""
    cw, ch = size
    card = Image.new("RGB", (cw, ch), "white")
    d = ImageDraw.Draw(card)
    ph = foto_producto(idx)
    if ph is not None:
        bg = ph.getpixel((3, 3))
        card.paste(bg, [0, 0, cw, ch])
        ph = ImageOps.contain(ph, (cw - 16, ch - 16), Image.LANCZOS)
        card.paste(ph, ((cw - ph.width) // 2, (ch - ph.height) // 2))
    else:
        card.paste("#D6D6D8", [0, 0, cw, ch])
        f = serif(40, "Medium")
        for k, line in enumerate(wrap(d, marca, f, cw - 40)):
            d.text((cw / 2, ch / 2 - 30 + k * 44), line, font=f, fill=SOFT, anchor="mm")
        d.text((cw / 2, ch - 40), "Foto al cotizar", font=sans(18), fill=SOFT, anchor="mm")
    return card


def categoria_pages(num, title, sub, items, start_n, per_page=6):
    pages = []
    chunks = [items[i:i + per_page] for i in range(0, len(items), per_page)]
    cols, gap, cw, ch = 3, 24, 290, 300
    for c, chunk in enumerate(chunks):
        im, d = page(start_n + len(pages))
        d.text((80, 150), f"{num:02d}", font=serif(36, "Medium"), fill=SOFT, features=["lnum"])
        d.text((80, 185), title + (" (cont.)" if c else ""), font=serif(70), fill=INK)
        d.text((80, 282), sub, font=sans(24), fill=SOFT)
        for k, (marca, modelo, idx) in enumerate(chunk):
            x = 80 + (k % cols) * (cw + gap)
            y = 350 + (k // cols) * 450
            im.paste(tarjeta(marca, modelo, idx, (cw, ch)), (x, y))
            spaced(d, (x, y + ch + 26), marca.upper(), sans(16, "SemiBold"), SOFT, 2, anchor="l")
            f = serif(27, "Medium")
            lines = wrap(d, modelo, f, cw)
            if len(lines) > 3:
                lines = lines[:3]
                lines[2] = lines[2].rstrip(" -(") + "…"
            for j, line in enumerate(lines):
                d.text((x, y + ch + 50 + j * 30), line, font=f, fill=INK, features=["lnum"])
        pages.append(im)
    return pages


def cierre(n):
    im = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(im)
    spaced(d, (W / 2, 470), "NORRLAND", serif(76), "#EDEDEE", 26)
    d.text((W / 2, 610), "¿Te gustó algo?", font=serif(64, italic=True), fill="#EDEDEE", anchor="mm")
    d.text((W / 2, 690), "Escríbenos por mensaje directo y te cotizamos.", font=sans(28), fill="#BDBDC0", anchor="mm")
    d.rounded_rectangle([W / 2 - 230, 780, W / 2 + 230, 860], radius=40, outline="#EDEDEE", width=2)
    d.text((W / 2, 820), "@norrlandstore", font=sans(32, "SemiBold"), fill="#EDEDEE", anchor="mm")
    d.text((W / 2, 930), "Instagram · TikTok", font=sans(24), fill="#9A9A9E", anchor="mm")
    notas = ["Solo productos originales, comprados en la tienda oficial de cada marca.",
             "Precios en colones al cotizar: incluyen envío e impuestos.",
             "Disponibilidad, tallas y colores sujetos a la tienda oficial."]
    for k, t in enumerate(notas):
        d.text((W / 2, 1110 + k * 40), t, font=sans(22), fill="#9A9A9E", anchor="mm")
    return im


def main(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for k, r in enumerate(csv.DictReader(open(ROOT / "productos.csv", encoding="utf-8"))):
        r["_idx"] = k  # fila en productos.csv = nombre de la foto
        if r["marca"] not in EXCLUIR and k not in SIN_FOTO:
            rows.append(r)
    pages = [portada(), como_funciona(2)]
    usados = set()
    for num, (title, sub, prefs) in enumerate(CATEGORIAS, 1):
        items = []
        for i, r in enumerate(rows):
            if any(r["categoria_prenda"].startswith(p) for p in prefs):
                items.append((r["marca"], NOMBRE.get(r["_idx"], r["modelo_exacto"]), r["_idx"]))
                usados.add(i)
        items.sort(key=lambda it: not any((FOTOS / f"{it[2]:02d}{e}").exists() for e in (".jpg", ".png")))
        pages += categoria_pages(num, title, sub, items, len(pages) + 1)
    faltan = [rows[i]["marca"] + " " + rows[i]["modelo_exacto"] for i in range(len(rows)) if i not in usados]
    assert not faltan, f"sin categoría: {faltan}"
    pages.append(cierre(len(pages) + 1))
    for k, p in enumerate(pages, 1):
        p.save(out / f"{k:02d}.png")
    pages[0].save(out / "catalogo_norrland.pdf", save_all=True, append_images=pages[1:], resolution=144)
    print(f"ok {len(pages)} páginas, {len(usados)} productos en {out}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "catalogo")
