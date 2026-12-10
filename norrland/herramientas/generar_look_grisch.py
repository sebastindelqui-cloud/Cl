#!/usr/bin/env python3
"""«Así se logra el look Grisch en Costa Rica»: guía por categorías con cortes rápidos.

Estructura inspirada en @clubowners_ (láminas de categoría, «anti-Grisch» con X roja,
tarjetas de color, cierre pidiendo comentarios). Usa clips de @clubowners_ con su permiso
(según el fundador, 2026-12-10): se recorta la parte superior de cada toma para no repetir
sus subtítulos y se deja el crédito visible.

Uso:  python3 generar_look_grisch.py <carpeta_salida>
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

import generar_estilo_rapido as gr
from generar_estilo_rapido import W, H, FPS, BOLD, BLACK, RED, WHITE, NAVY, caption, tilted_card

UP = Path("/root/.claude/uploads/7d093f2c-4d10-53cd-9280-c217f8755b7e")
CLIPS = {
    "v1": UP / "03e5647f-v14044g50000dbt6fffog65rrd552fgg.mp4",
    "v2": UP / "0942137e-v10044g50000dc1l9gvog65ndcd4d4lg.mp4",
    "v3": UP / "d4d3ee79-v10025g50000dbugor7og65gar4suleg.mp4",
}
CREDITO = "Video: @clubowners_ (con permiso)"
CROP_TOP = 0.45  # parte superior de la toma, por encima de sus subtítulos

GUION = [  # solo material de @clubowners_ (con permiso) y gráficos propios; sin Pexels
    (1.3, "clip", ("v1", 0.0), "ASÍ SE LOGRA EL LOOK *GRISCH*"),
    (1.0, "clip", ("v2", 0.0), "EN !COSTA RICA!"),
    (0.8, "title", "CAMISAS Y POLOS", ""),
    (1.2, "cross", None, "NADA DE !LOGOS GIGANTES!"),
    (1.2, "clip", ("v1", 24.0), "POLO DE *PIQUÉ*, LOGO PEQUEÑO"),
    (1.2, "clip", ("v2", 9.2), "SUÉTER *SOBRE LOS HOMBROS*"),
    (1.1, "color", (NAVY, "NAVY"), "EN *AZUL MARINO*"),
    (0.8, "title", "PANTALONES", ""),
    (1.0, "clip", ("v2", 10.7), "QUE PAREZCA *A MEDIDA*,"),
    (1.2, "clip", ("v3", 10.0, (0.0, 0.58)), "RECTOS Y EN TONOS *OSCUROS*"),
    (0.8, "title", "ZAPATOS", ""),
    (1.2, "clip", ("v3", 14.0, (0.68, 0.97)), "TENIS DE *PERFIL BAJO* O LOAFERS"),
    (0.8, "title", "ACCESORIOS", ""),
    (1.1, "clip", ("v3", 14.0, (0.0, 0.58)), "UN *CINTURÓN* DE CUERO,"),
    (1.1, "clip", ("v2", 32.0), "Y GAFAS *CLÁSICAS*."),
    (1.4, "clip", ("v1", 26.0), "SI BUSCÁS ESTAS PRENDAS *ORIGINALES*"),
    (1.1, "clip", ("v3", 3.0, (0.0, 0.58)), "EN !COSTA RICA!,"),
    (1.2, "end", None, ""),
    (1.6, "clip", ("v1", 36.0), "¿TE GUSTA *ESTE ESTILO*? !COMENTÁ!"),
    (1.5, "end", None, ""),
]


def read_clip(key, start, n):
    src = CLIPS[key]
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start), "-i", str(src), "-frames:v", str(n),
           "-vf", f"fps={FPS},scale=576:1024", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    size = 576 * 1024 * 3
    frames = [Image.frombytes("RGB", (576, 1024), raw[i:i + size]) for i in range(0, len(raw), size)]
    while len(frames) < n:
        frames.append(frames[-1])
    return frames[:n]


def clip_frames(key, start, cap, n, box=(0.0, CROP_TOP)):
    credit_f = ImageFont.truetype(BOLD, 30)
    for k, fr in enumerate(read_clip(key, start, n)):
        top = fr.crop((0, int(1024 * box[0]), 576, int(1024 * box[1])))
        bg = ImageOps.fit(top, (W, H)).filter(ImageFilter.GaussianBlur(28))
        bg = Image.blend(bg, Image.new("RGB", (W, H), "black"), 0.4)
        cw = min(940, int(880 * top.width / top.height))
        card = ImageOps.fit(top, (cw, int(cw * top.height / top.width)), Image.LANCZOS)
        card = ImageOps.expand(card, border=14, fill="white")
        bg.paste(card, ((W - card.width) // 2, 330))
        d = ImageDraw.Draw(bg)
        d.text((W / 2, 330 + card.height + 40), CREDITO, font=credit_f, fill="#DDDDDD", anchor="mm")
        yield caption(bg, cap, y=1450)


def scene(kind, data, cap, n):
    if kind == "clip":
        yield from clip_frames(data[0], data[1], cap, n, *data[2:])
    elif kind == "title":
        fr = Image.new("RGB", (W, H), "black")
        ImageDraw.Draw(fr).text((W / 2, H / 2), data, font=ImageFont.truetype(BLACK, 110),
                                fill=RED, anchor="mm")
        for _ in range(n):
            yield fr
    elif kind == "brandcap":
        for fr in gr.scene_frames("brand", data, "", n):
            yield caption(fr, cap, y=1640, size=84)
    elif kind == "color":
        col, label = data
        fr = Image.new("RGB", (W, H), "#E9E9E9")
        d = ImageDraw.Draw(fr)
        d.rectangle([250, 480, 830, 1200], fill="white", outline="#CCCCCC", width=3)
        d.rectangle([280, 510, 800, 1030], fill=col)
        d.text((290, 1075), "COLOR", font=ImageFont.truetype(BOLD, 40), fill="black", anchor="lm")
        d.text((290, 1135), label, font=ImageFont.truetype(BOLD, 34), fill="#444444", anchor="lm")
        fr = caption(fr, cap, y=1420)
        for _ in range(n):
            yield fr
    else:  # photo, cross, end: los del generador de cortes rápidos
        yield from gr.scene_frames(kind, data, cap, n)


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    name = "v_asi_se_logra_look_grisch"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-preset", "medium", "-crf", "21", "-movflags", "+faststart", str(out / f"{name}.mp4")]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t, voz = 0.0, []
    for k, (secs, kind, data, cap) in enumerate(GUION):
        n = round(secs * FPS)
        for i, fr in enumerate(scene(kind, data, cap, n)):
            if k == 0 and i == 0:
                fr.save(out / f"{name}_portada.png")
            p.stdin.write(fr.tobytes())
        texto = (data if kind == "title" else cap).replace("*", "").replace("!", "")
        if texto:
            voz.append(f"{t:5.1f} s  {texto.capitalize()}")
        t += n / FPS
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError("ffmpeg falló")
    (out / f"{name}_guion_voz.txt").write_text(
        "Guion para la voz (texto a voz; ajustar a los cortes)\n"
        f"Descripción del vídeo: incluir «{CREDITO}».\n\n" + "\n".join(voz) + "\n")
    print("ok", name, f"{t:.1f} s")


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "look"))
