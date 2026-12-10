#!/usr/bin/env python3
"""Vídeo de cortes rápidos inspirado en el formato de @clubowners_ (TikTok).

Rasgos copiados del formato (no del contenido): un corte cada ~1 s, subtítulos grandes
en mayúsculas con palabra clave en amarillo o rojo, tarjetas de marca con foto inclinada,
pin de ubicación, X roja de «anti-Grisch» y cierre pidiendo comentarios.
Fotos: norrland/fotos/. Sin voz ni música (guion de voz en GUION).

Uso:  python3 generar_estilo_rapido.py <carpeta_salida>
"""
import random
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H, FPS = 1080, 1920, 30
FOTOS = Path(__file__).resolve().parent.parent / "fotos"
BOLD = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
YEL, RED, WHITE, NAVY = "#FFD21F", "#E5322D", "#FFFFFF", "#1B2A41"
random.seed(7)

# (segundos, tipo, foto/dato, subtítulo). *palabra* = amarillo, !palabra! = rojo.
GUION = [
    (1.3, "photo", "estocolmo_calle_torre", "EL *ESTILO* GRISCH,"),
    (0.9, "photo", "yate_hombre_relajado", "¿Y POR QUÉ"),
    (1.1, "photo", "yate_cubierta_costa", "DEBERÍAS *CONOCERLO*?"),
    (1.2, "flag", None, "ES UN *MOVIMIENTO*"),
    (1.6, "pin", "estocolmo_plaza", "QUE NACIÓ EN *ESTOCOLMO*"),
    (1.2, "photo", "estocolmo_calle_1", "ENTRE EL *OLD MONEY*"),
    (1.1, "photo", "estocolmo_noche", "Y EL *NEW MONEY*."),
    (0.9, "photo", "camisas_tienda", "LAS *MARCAS*"),
    (1.0, "photo", "punto_doblado_2", "DE ESTE *MOVIMIENTO*:"),
    (1.0, "brand", ("RALPH LAUREN", "MARCA_ralphlauren_flatlay_1"), ""),
    (1.0, "brand", ("LACOSTE", "MARCA_lacoste_polo_azul"), ""),
    (1.0, "brand", ("TISSOT", "MARCA_tissot_prx"), ""),
    (1.0, "brand", ("RAY-BAN", "MARCA_rayban_wayfarer_hombre"), ""),
    (1.0, "brand", ("HERMÈS", "MARCA_hermes_cinturon_h"), ""),
    (1.4, "cross", None, "LOGOS GIGANTES = !ANTI-GRISCH!"),
    (1.2, "photo", "tenis_cancha_reja", "AQUÍ GANA LO *DISCRETO*"),
    (1.3, "swatch", None, "NAVY · BEIGE · BLANCO"),
    (1.0, "photo", "polo_caballos_2", "CALCE *PERFECTO*"),
    (1.1, "photo", "auto_clasico_cuero", "Y *CUERO* DE CALIDAD."),
    (1.2, "photo", "cr_isla_aerea", "Y AHORA ESTÁ *LLEGANDO*"),
    (1.2, "photo", "guanacaste_bahia", "A !COSTA RICA!."),
    (1.2, "photo", "MARCA_lacoste_polo_rojo", "PRENDAS *100 % ORIGINALES*"),
    (1.4, "photo", "camisas_dobladas", "*BAJO PEDIDO* Y CON FACTURA"),
    (1.3, "photo", "marina_atardecer", "¿TE GUSTA *ESTE ESTILO*?"),
    (1.5, "photo", "estocolmo_atardecer", "DÉJAMELO EN !COMENTARIOS!."),
    (2.0, "end", None, ""),
]


def load(name):
    return Image.open(FOTOS / f"{name}.jpg").convert("RGB")


def cover(img, scale=1.0):
    return ImageOps.fit(img, (int(W * scale), int(H * scale)), Image.LANCZOS)


def kenburns(img, n, darken=0.22):
    """Zoom lento hacia adentro o hacia afuera (alterna) con leve paneo."""
    z0, z1 = (1.0, 1.12) if random.random() < 0.6 else (1.12, 1.0)
    base = cover(img, 1.14)
    dx = random.choice([-1, 1]) * 30
    shade = Image.new("RGB", (W, H), "black")
    for i in range(n):
        t = i / max(1, n - 1)
        z = z0 + (z1 - z0) * t
        cw, ch = int(W * 1.14 / z), int(H * 1.14 / z)
        x = (base.width - cw) // 2 + int(dx * (t - 0.5))
        y = (base.height - ch) // 2
        fr = base.crop((x, y, x + cw, y + ch)).resize((W, H), Image.BILINEAR)
        yield Image.blend(fr, shade, darken)


def caption(img, text, y=1000, size=92):
    """Subtítulo centrado, mayúsculas, borde negro y palabras resaltadas."""
    if not text:
        return img
    d = ImageDraw.Draw(img)
    font = ImageFont.truetype(BOLD, size)
    fixed, state = [], None
    for raw in text.split():
        col = state
        if raw.startswith("*"):
            col = state = YEL
        elif raw.startswith("!"):
            col = state = RED
        core = raw.rstrip(".,:?")
        if core.endswith(("*", "!")):
            state = None
        fixed.append((raw.replace("*", "").replace("!", ""), col or WHITE))
    lines, cur = [], []
    for w, col in fixed:
        trial = " ".join(x for x, _ in cur + [(w, col)])
        if cur and d.textlength(trial, font=font) > W - 140:
            lines.append(cur)
            cur = []
        cur.append((w, col))
    lines.append(cur)
    lh = int(size * 1.12)
    yy = y - (len(lines) - 1) * lh / 2
    space = d.textlength(" ", font=font)
    for line in lines:
        total = sum(d.textlength(w, font=font) for w, _ in line) + space * (len(line) - 1)
        x = (W - total) / 2
        for w, col in line:
            d.text((x, yy), w, font=font, fill=col, anchor="lm", stroke_width=9, stroke_fill="black")
            x += d.textlength(w, font=font) + space
        yy += lh
    return img


def tilted_card(photo, box=(760, 900), angle=None):
    card = ImageOps.fit(photo, box, Image.LANCZOS)
    card = ImageOps.expand(card, border=18, fill="white")
    angle = random.uniform(-5, 5) if angle is None else angle
    shadow = Image.new("RGBA", (card.width + 60, card.height + 60), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rectangle([30, 40, card.width + 30, card.height + 40], fill=(0, 0, 0, 150))
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    shadow.paste(card, (30, 30))
    return shadow.rotate(angle, expand=True, resample=Image.BICUBIC)


def scene_frames(kind, data, cap, n):
    if kind == "photo":
        for fr in kenburns(load(data), n):
            yield caption(fr, cap)
    elif kind == "brand":
        name, ph = data
        img = load(ph)
        bg = Image.blend(cover(img).filter(ImageFilter.GaussianBlur(30)), Image.new("RGB", (W, H), "black"), 0.45)
        card = tilted_card(img)
        f = ImageFont.truetype(BLACK, 130 if len(name) < 10 else 112)
        for i in range(n):
            fr = bg.copy()
            s = 0.92 + 0.08 * min(1, i / 6)  # entra con un pequeño «pop»
            c = card.resize((int(card.width * s), int(card.height * s)), Image.BICUBIC)
            fr.paste(c, ((W - c.width) // 2, 1080 - c.height // 2), c)
            ImageDraw.Draw(fr).text((W / 2, 250), name, font=f, fill=WHITE, anchor="mm",
                                    stroke_width=8, stroke_fill="black")
            yield fr
    elif kind == "flag":
        fr = Image.new("RGB", (W, H), YEL)
        d = ImageDraw.Draw(fr)
        fw, fh, x0, y0 = 640, 400, (W - 640) // 2, 560
        d.rectangle([x0, y0, x0 + fw, y0 + fh], fill="#006AA7", outline="black", width=8)
        d.rectangle([x0 + 200, y0, x0 + 280, y0 + fh], fill="#FECC00")
        d.rectangle([x0, y0 + 160, x0 + fw, y0 + 240], fill="#FECC00")
        d.rectangle([x0, y0, x0 + fw, y0 + fh], outline="black", width=8)
        fr = caption(fr, cap, y=1250)
        for _ in range(n):
            yield fr
    elif kind == "pin":
        img = load(data)
        fr = Image.new("RGB", (W, H), "#0D0D0D")
        d = ImageDraw.Draw(fr)
        f = ImageFont.truetype(BOLD, 44)
        label = "Estocolmo, Suecia"
        tw = d.textlength(label, font=f)
        px = (W - tw) / 2 - 30
        d.ellipse([px - 16, 270, px + 16, 302], fill=RED)
        d.polygon([(px - 14, 292), (px + 14, 292), (px, 322)], fill=RED)
        d.ellipse([px - 6, 280, px + 6, 292], fill="#0D0D0D")
        d.text((W / 2 + 15, 295), label, font=f, fill=WHITE, anchor="mm")
        frame = Image.new("RGB", (900, 720), "#6B4A2B")  # marco tipo TV antigua
        inner = ImageOps.fit(img, (780, 600), Image.LANCZOS)
        frame.paste(inner, (60, 60))
        mask = Image.new("L", frame.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, *frame.size], radius=60, fill=255)
        fr.paste(frame, ((W - 900) // 2, 420), mask)
        fr = caption(fr, cap, y=1400)
        for _ in range(n):
            yield fr
    elif kind == "cross":
        fr = Image.new("RGB", (W, H), "#222222")
        d = ImageDraw.Draw(fr)
        f = ImageFont.truetype(BLACK, 300)
        for k, (txt, col, yy) in enumerate([("LOGO", "#FF3EA5", 520), ("LOGO", "#2BD9FE", 830)]):
            d.text((W / 2, yy), txt, font=f, fill=col, anchor="mm")
        d.line([(170, 380), (910, 980)], fill=RED, width=40)
        d.line([(910, 380), (170, 980)], fill=RED, width=40)
        fr = caption(fr, cap, y=1300)
        for _ in range(n):
            yield fr
    elif kind == "swatch":
        fr = Image.new("RGB", (W, H), "white")
        d = ImageDraw.Draw(fr)
        for k, col in enumerate([NAVY, "#D8C8A8", "#F5F1E8"]):
            d.rectangle([k * W // 3, 0, (k + 1) * W // 3, H], fill=col)
        fr = caption(fr, cap, y=1000, size=80)
        for _ in range(n):
            yield fr
    elif kind == "end":
        fr = Image.new("RGB", (W, H), NAVY)
        d = ImageDraw.Draw(fr)
        d.text((W / 2, 820), "NORRLAND", font=ImageFont.truetype(BLACK, 120), fill="#F5F1E8", anchor="mm")
        d.rounded_rectangle([190, 930, 890, 1030], radius=50, outline="#F5F1E8", width=4)
        d.text((W / 2, 980), "@norrlandstore", font=ImageFont.truetype(BOLD, 52), fill="#F5F1E8", anchor="mm")
        d.text((W / 2, 1110), "Originales · bajo pedido · Costa Rica", font=ImageFont.truetype(BOLD, 40),
               fill="#D8C8A8", anchor="mm")
        for _ in range(n):
            yield fr


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    name = "v_grisch_cortes_rapidos"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-preset", "medium", "-crf", "21", "-movflags", "+faststart", str(out / f"{name}.mp4")]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t = 0.0
    voz = []
    for k, (secs, kind, data, cap) in enumerate(GUION):
        n = round(secs * FPS)
        for i, fr in enumerate(scene_frames(kind, data, cap, n)):
            if k == 0 and i == 0:
                fr.save(out / f"{name}_portada.png")
            p.stdin.write(fr.tobytes())
        texto = cap.replace("*", "").replace("!", "")
        if kind == "brand":
            texto = data[0].title()
        if texto:
            voz.append(f"{t:5.1f} s  {texto}")
        t += n / FPS
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError("ffmpeg falló")
    (out / f"{name}_guion_voz.txt").write_text(
        "Guion para la voz (pegarlo en texto a voz y ajustar a los cortes)\n\n" + "\n".join(voz) + "\n")
    print("ok", name, f"{t:.1f} s")


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "rapido"))
