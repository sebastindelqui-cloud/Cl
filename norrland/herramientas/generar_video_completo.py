#!/usr/bin/env python3
"""Vídeo completo con voz y música: «Así se logra el look Grisch en Costa Rica».

- Voz: Piper TTS, voz es_MX «claude» (licencia Apache-2.0, uso comercial permitido).
  Modelo en VOZ_DIR (se descarga de huggingface.co/rhasspy/piper-voices).
- Música: base sintetizada aquí mismo (sin derechos de terceros), con la voz por encima.
- Imagen: clips de cuentas Grisch que dieron permiso (crédito visible). Si existe
  norrland/fotos/marcas/<nombre>.jpg (fotos que den las marcas), se usa en la escena de producto.

Uso:  python3 generar_video_completo.py <carpeta_salida>
"""
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image

import generar_estilo_rapido as gr
import generar_look_grisch as gl
from generar_estilo_rapido import W, H, FPS, NAVY

VOZ_DIR = Path("/tmp/claude-0/s/663990631778/scratchpad/voz")
MODELO = VOZ_DIR / "es_MX-claude-high.onnx"
MARCAS = Path(__file__).resolve().parent.parent / "fotos" / "marcas"
SR = 44100

# (voz, subtítulo, visual). Visual: lista de tramos (video, inicio, segundos, recorte) que se
# encadenan hasta cubrir la duración de la voz; o ("cross",) / ("end",) / ("brand", NOMBRE, foto).
ESCENAS = [
    ("¿Querés el look Grisch? Así se logra.", "ASÍ SE LOGRA EL LOOK *GRISCH*",
     [("v1", 0.0, 0.7, None), ("v2", 0.0, 0.9, None), ("v3", 3.0, 2.0, (0.0, 0.58))]),
    ("Es el estilo de Estocolmo: entre el old money y el streetwear.",
     "ENTRE EL *OLD MONEY* Y EL STREETWEAR",
     [("v3", 6.2, 1.6, (0.0, 0.58)), ("v3", 0.3, 2.4, (0.0, 0.58))]),
    ("Arriba, un polo de piqué con logo pequeño,", "POLO DE *PIQUÉ*, LOGO PEQUEÑO",
     [("v1", 24.3, 0.9, (0.0, 0.5)), ("v2", 1.0, 1.0, (0.0, 0.5)), ("brand", "LACOSTE", "lacoste_polo")]),
    ("y un suéter sobre los hombros, en azul marino.", "SUÉTER *SOBRE LOS HOMBROS*",
     [("v2", 9.0, 1.6, (0.0, 0.5)), ("brand", "RALPH LAUREN", "ralphlauren_quarterzip")]),
    ("Nada de logos gigantes.", "NADA DE !LOGOS GIGANTES!", [("cross",)]),
    ("Pantalones rectos, que parezcan hechos a medida.", "RECTOS Y *A MEDIDA*",
     [("v2", 10.7, 1.1, None), ("v3", 10.0, 1.9, (0.0, 0.58))]),
    ("Tenis de perfil bajo o loafers de cuero.", "TENIS DE *PERFIL BAJO* O LOAFERS",
     [("v3", 14.0, 1.9, (0.68, 0.97)), ("brand", "AXEL ARIGATO", "axelarigato_clean90")]),
    ("Y para cerrar: cinturón de cuero, reloj de acero y gafas clásicas.",
     "CINTURÓN, *RELOJ* Y GAFAS *CLÁSICAS*",
     [("v3", 14.0, 1.4, (0.0, 0.58)), ("brand", "TISSOT", "tissot_prx"), ("v2", 32.0, 1.4, (0.0, 0.55))]),
    ("En Norrland lo conseguís original, bajo pedido y con factura.",
     "*ORIGINAL*, BAJO PEDIDO Y CON FACTURA",
     [("v1", 26.0, 1.2, None), ("v3", 27.0, 1.3, (0.0, 0.55))]),
    ("¿Te gusta este estilo? Comentá y seguinos.", "¿TE GUSTA *ESTE ESTILO*? !COMENTÁ!",
     [("v1", 36.0, 3.0, None)]),
    ("Norrland. Ropa original en Costa Rica.", "", [("end",)]),
]


def tts(text, path, speed=0.88):
    subprocess.run([sys.executable, "-m", "piper", "-m", str(MODELO), "--length-scale", str(speed),
                    "-f", str(path)], input=text.encode(), check=True, capture_output=True)
    with wave.open(str(path)) as w:
        sr, n = w.getframerate(), w.getnframes()
        data = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
    # remuestreo lineal a 44,1 kHz
    t_new = np.linspace(0, len(data) / sr, int(len(data) * SR / sr), endpoint=False)
    return np.interp(t_new, np.arange(len(data)) / sr, data)


def musica(seconds, bpm=112):
    """Base propia: pad de acordes, bajo, bombo, palmas y hi-hat."""
    n = int(seconds * SR)
    t = np.arange(n) / SR
    beat = 60 / bpm
    out = np.zeros(n)
    notes = {"A": 220.0, "F": 174.61, "C": 261.63, "G": 196.0}
    chords = [("A", [220.0, 261.63, 329.63]), ("F", [174.61, 220.0, 261.63]),
              ("C", [196.0, 261.63, 329.63]), ("G", [196.0, 246.94, 293.66])]
    bar = 4 * beat
    for k in range(int(seconds / bar) + 1):
        root, freqs = chords[k % 4]
        s, e = int(k * bar * SR), min(n, int((k + 1) * bar * SR))
        if s >= n:
            break
        tt = t[s:e] - k * bar
        env = np.minimum(1, tt / 0.3) * np.minimum(1, (bar - tt) / 0.2)
        out[s:e] += 0.05 * env * sum(np.sin(2 * np.pi * f * tt) for f in freqs)
        for q in range(8):  # bajo en corcheas
            bs = s + int(q * beat / 2 * SR)
            be = min(e, bs + int(beat / 2 * SR * 0.9))
            bt = (np.arange(be - bs)) / SR
            out[bs:be] += 0.12 * np.exp(-bt * 6) * np.sin(2 * np.pi * notes[root] / 2 * bt)
    rng = np.random.default_rng(1)
    for b in range(int(seconds / beat) + 1):
        s = int(b * beat * SR)
        if s >= n:
            break
        L = min(n - s, int(0.25 * SR))
        bt = np.arange(L) / SR
        if b % 2 == 0:  # bombo
            f = 50 + 70 * np.exp(-bt * 30)
            out[s:s + L] += 0.5 * np.exp(-bt * 9) * np.sin(2 * np.pi * np.cumsum(f) / SR)
        else:  # palmas
            out[s:s + L] += 0.12 * np.exp(-bt * 25) * rng.standard_normal(L)
        hs = s + int(beat / 2 * SR)  # hi-hat a contratiempo
        if hs < n:
            HL = min(n - hs, int(0.05 * SR))
            noise = rng.standard_normal(HL)
            noise = np.diff(noise, prepend=0)  # agudo
            out[hs:hs + HL] += 0.05 * np.exp(-np.arange(HL) / SR * 60) * noise
    fade = int(1.5 * SR)
    out[-fade:] *= np.linspace(1, 0, fade)
    return out / (np.abs(out).max() + 1e-9)


def frames_escena(vis, cap, n):
    out = []
    i = 0
    while len(out) < n:
        seg = vis[i % len(vis)]
        i += 1
        if seg[0] == "brand":
            foto = MARCAS / f"{seg[2]}.jpg"
            if not foto.exists():
                if all(s[0] == "brand" for s in vis):
                    break
                continue
            k = min(n - len(out), int(1.2 * FPS))
            gr.FOTOS = MARCAS  # tarjeta de marca con la foto que den las marcas
            out += [gr.caption(fr, cap, y=1640, size=84) for fr in gr.scene_frames("brand", (seg[1], seg[2]), "", k)]
        elif seg[0] in ("cross", "end"):
            out += list(gr.scene_frames(seg[0], None, cap, n - len(out)))
        else:
            key, start, secs, box = seg
            k = min(n - len(out), int(secs * FPS))
            out += list(gl.clip_frames(key, start, cap, k, *([box] if box else [])))
        if i > 50:
            break
    while len(out) < n:
        out.append(out[-1])
    return out[:n]


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    name = "v_look_grisch_con_voz"
    tmp = out / "_tmp"
    tmp.mkdir(exist_ok=True)
    voces, durs = [], []
    for k, (texto, _, _) in enumerate(ESCENAS):
        v = tts(texto, tmp / f"v{k}.wav")
        voces.append(v)
        durs.append(max(1.2, len(v) / SR + 0.25))
    total = sum(durs)
    # pista de voz y música con «ducking»
    voz = np.zeros(int(total * SR) + SR)
    pos = 0.0
    for v, d in zip(voces, durs):
        s = int((pos + 0.05) * SR)
        voz[s:s + len(v)] += v
        pos += d
    voz = voz[:int(total * SR)]
    mus = musica(total)
    env = np.convolve(np.abs(voz) > 0.02, np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")
    mix = 0.95 * voz / (np.abs(voz).max() + 1e-9) + mus * (0.28 - 0.18 * np.clip(env * 3, 0, 1))
    mix = np.clip(mix / max(1, np.abs(mix).max()), -1, 1)
    audio = tmp / "audio.wav"
    with wave.open(str(audio), "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix * 32767 * 0.9).astype(np.int16).tobytes())
    # vídeo
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(audio),
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "21",
           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(out / f"{name}.mp4")]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    acc = 0.0
    written = 0
    for k, ((texto, cap, vis), d) in enumerate(zip(ESCENAS, durs)):
        acc += d
        n = round(acc * FPS) - written
        for i, fr in enumerate(frames_escena(vis, cap, n)):
            if k == 0 and i == 0:
                fr.save(out / f"{name}_portada.png")
            p.stdin.write(fr.tobytes())
        written += n
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError("ffmpeg falló")
    print("ok", name, f"{total:.1f} s")


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "completo"))
