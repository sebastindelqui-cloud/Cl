#!/usr/bin/env python3
"""Versiones con foto de fondo de los vídeos de la semana 1 y de los formatos.

Cada escena puede llevar una foto de norrland/fotos/ (velo navy para que el texto
se lea y un zoom lento). Las escenas sin foto quedan con el fondo de color original.
Sin voz ni música.

Uso:  python3 generar_con_fotos.py <carpeta_salida>
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageOps

import generar_videos as gv
import generar_formatos as gf
from generar_videos import NAVY, OFF, W, H, FPS, FADE_S, render_scene

FOTOS = Path(__file__).resolve().parent.parent / "fotos"
ZOOM = 0.08  # zoom total durante la escena

# Foto por escena (None = fondo de color). Mismo orden que las escenas del guion.
MAPA = {
    # Estilo de foto que usa el contenido old money / Grisch en TikTok: yates y veleros,
    # tenis en arcilla, polo a caballo, autos clásicos y calles de Estocolmo.
    # Las escenas que nombran un producto usan fotos de productos del catálogo (prefijo MARCA_).
    "dia01_que_es_grisch": ["estocolmo_calle_torre", "estocolmo_plaza", "MARCA_ralphlauren_flatlay_1",
                            "yate_cubierta_costa", None],
    "dia02_uniforme_calor": ["guanacaste_bahia", "MARCA_lacoste_polo_azul", "camisas_tienda", None,
                             "yate_hombre_relajado", "MARCA_ralphlauren_flatlay_2", None],
    "dia03_como_saber_si_es_original": ["camisas_doblando", None, "MARCA_tommy_camisa_etiqueta", None,
                                        "camisas_tienda", None],
    "dia04_regalos_lujo_discreto": ["cena_mesa_velas", None, None, "MARCA_hermes_cinturon_h",
                                    "estocolmo_atardecer", None],
    "dia05_gant": ["estocolmo_velero_historico", None, None, "estocolmo_noche", "camisas_dobladas", None],
    "dia06_cual_usarias": ["tenis_cancha_reja", None, None, "MARCA_lacoste_polo_rojo", None],
    "dia07_playa_guanacaste": ["cr_isla_aerea", "yate_hombre_relajado", None, None,
                               "MARCA_rayban_wayfarer_hombre", "marina_atardecer", None],
    "f1_grisch_101": ["estocolmo_calle_1", "punto_doblado_3", "MARCA_lacoste_polo_azul",
                      "polo_caballos_2", "MARCA_hermes_cinturon_h", "MARCA_tissot_prx", None],
    "f2_receta_cena_fin_de_ano": ["cena_31_dic", "camisas_tienda", None, "auto_clasico_cuero",
                                  "MARCA_hermes_cinturon_h", "MARCA_tissot_prx", None],
    "f3_dato_quarter_zip": ["punto_doblado_2", "punto_doblado_1", None, "velero_bn",
                            "auto_clasico_atardecer", None],
    "f6_mito_realidad": ["estocolmo_calle_2", None, "estocolmo_plaza", None, "tenis_arcilla_lineas",
                         None, "camisas_tienda", None],
}


def text_mask(blocks, cta):
    """Máscara (L) del texto renderizado en claro sobre navy."""
    im = render_scene(NAVY, blocks, cta).convert("L")
    lo = Image.new("RGB", (1, 1), NAVY).convert("L").getpixel((0, 0))
    hi = Image.new("RGB", (1, 1), OFF).convert("L").getpixel((0, 0))
    return im.point(lambda v: max(0, min(255, int((v - lo) * 255 / (hi - lo)))))


def photo_frames(photo, blocks, cta, n):
    src = Image.open(FOTOS / f"{photo}.jpg").convert("RGB")
    base = ImageOps.fit(src, (int(W * (1 + ZOOM)) + 2, int(H * (1 + ZOOM)) + 2), Image.LANCZOS)
    veil = Image.new("RGB", (W, H), NAVY)
    ink = Image.new("RGB", (W, H), OFF)
    mask = text_mask(blocks, cta)
    for i in range(n):
        z = 1 + ZOOM * i / max(1, n - 1)
        # recorte que se va cerrando sobre el centro = zoom lento hacia adentro
        cw, ch = int(W * (1 + ZOOM) / z), int(H * (1 + ZOOM) / z)
        x, y = (base.width - cw) // 2, (base.height - ch) // 2
        fr = base.crop((x, y, x + cw, y + ch)).resize((W, H), Image.BILINEAR)
        fr = Image.blend(fr, veil, 0.58)
        fr.paste(ink, (0, 0), mask)
        yield fr


def make(name, scenes, photos, scene_s, out):
    n = int(scene_s * FPS)
    fade = int(FADE_S * FPS)
    clips = []
    for sc, ph in zip(scenes, photos):
        if isinstance(sc, Image.Image):
            clips.append(lambda sc=sc: (sc for _ in range(n)))
        elif ph:
            bg, blocks, *cta = sc
            clips.append(lambda ph=ph, b=blocks, c=bool(cta and cta[0]): photo_frames(ph, b, c, n))
        else:
            img = render_scene(*sc)
            clips.append(lambda img=img: (img for _ in range(n)))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
           "-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "21",
           "-movflags", "+faststart", str(out / f"{name}.mp4")]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    prev_tail = None
    for i, clip in enumerate(clips):
        frames = list(clip())
        if i == 0:
            frames[0].save(out / f"{name}_portada.png")
        if prev_tail is not None:  # fundido desde la escena anterior
            for k in range(fade):
                p.stdin.write(Image.blend(prev_tail[k], frames[k], (k + 1) / (fade + 1)).tobytes())
            frames = frames[fade:]
        last = i == len(clips) - 1
        body, prev_tail = (frames, None) if last else (frames[:-fade], frames[-fade:])
        for fr in body:
            p.stdin.write(fr.tobytes())
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError(f"ffmpeg falló en {name}")
    print("ok", name)


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "con_fotos")
    out.mkdir(parents=True, exist_ok=True)
    guiones = {k: (gv.SCENE_S, v) for k, v in gv.VIDEOS.items()}
    guiones.update(gf.FMT)
    for name, photos in MAPA.items():
        secs, scenes = guiones[name]
        assert len(scenes) == len(photos), name
        make(name, scenes, photos, secs, out)
