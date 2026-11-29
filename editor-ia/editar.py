"""Editor de reels con IA: video crudo -> reel vertical sin silencios, con zoom y subtítulos palabra por palabra.

Uso:
    python editar.py video.mp4
    python editar.py video.mp4 --gpu --musica fondo.mp3
    python editar.py video.mp4 --modelo medium --color 00E5FF --pausa 0.25
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

# ---------- 1. Transcripción ----------

def leer_audio(video):
    """Audio a 16 kHz mono con ffmpeg (evita depender de la versión de PyAV)."""
    import numpy as np
    out = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", video, "-vn",
                          "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(out.stdout, np.float32)


def transcribir(video, modelo, gpu, idioma):
    from faster_whisper import WhisperModel

    audio = leer_audio(video)

    intentos = [("cuda", "int8")] if gpu else []
    intentos.append(("cpu", "int8"))
    for device, compute in intentos:
        try:
            print(f"> Transcribiendo con Whisper '{modelo}' en {device.upper()}...")
            m = WhisperModel(modelo, device=device, compute_type=compute)
            segs, _ = m.transcribe(audio, language=idioma, word_timestamps=True, vad_filter=True)
            palabras = []
            for s in segs:
                for w in s.words or []:
                    t = w.word.strip()
                    if t:
                        palabras.append((w.start, w.end, t))
            return palabras
        except Exception as e:  # sin CUDA/cuDNN instalados -> sigue en CPU
            if device == "cpu":
                raise
            print(f"  No se pudo usar la GPU ({e.__class__.__name__}). Sigo con la CPU.")


# ---------- 2. Cortes: se quedan solo los tramos con voz ----------

def tramos_con_voz(palabras, pausa, margen, duracion):
    tramos = []
    for ini, fin, _ in palabras:
        a, b = max(0.0, ini - margen), min(duracion, fin + margen)
        if tramos and a - tramos[-1][1] <= pausa:
            tramos[-1][1] = max(tramos[-1][1], b)
        else:
            tramos.append([a, b])
    return [(a, b) for a, b in tramos if b - a > 0.05]


def mover_al_nuevo_tiempo(palabras, tramos):
    """Pasa los tiempos de cada palabra a la línea de tiempo ya recortada."""
    res, offset, i = [], 0.0, 0
    for a, b in tramos:
        while i < len(palabras) and palabras[i][0] < b:
            ini, fin, t = palabras[i]
            if fin > a:
                res.append((max(ini, a) - a + offset, min(fin, b) - a + offset, t))
            i += 1
        offset += b - a
    return res, offset


# ---------- 3. Subtítulos estilo reel (ASS) ----------

def ts(s):
    s = max(0.0, s)
    h, r = divmod(s, 3600)
    m, r = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{r:05.2f}"


def grupos(palabras, max_palabras):
    g = []
    for p in palabras:
        corte = not g or len(g[-1]) >= max_palabras or p[0] - g[-1][-1][1] > 0.6 \
            or re.search(r"[.!?,;:]$", g[-1][-1][2])
        if corte:
            g.append([p])
        else:
            g[-1].append(p)
    return g


def escribir_ass(palabras, ruta, color, max_palabras, ancho, alto):
    bgr = color[4:6] + color[2:4] + color[0:2]  # ASS usa BGR
    margen_v = int(alto * 0.27)
    cab = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {ancho}
PlayResY: {alto}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Reel,Arial Black,{int(alto*0.042)},&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,{int(alto*0.004)},2,2,60,60,{margen_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lineas = []
    for g in grupos(palabras, max_palabras):
        for j, (ini, fin, _) in enumerate(g):
            fin_evento = g[j + 1][0] if j + 1 < len(g) else fin
            partes = []
            for k, (_, _, t) in enumerate(g):
                t = t.upper().replace("{", "").replace("}", "")
                if k == j:
                    partes.append(r"{\c&H%s&\fscx112\fscy112}%s{\r}" % (bgr, t))
                else:
                    partes.append(t)
            lineas.append(f"Dialogue: 0,{ts(ini)},{ts(fin_evento)},Reel,,0,0,0,,{' '.join(partes)}")
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(cab + "\n".join(lineas) + "\n")


# ---------- 4. Render con ffmpeg ----------

def duracion_video(video):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nw=1:nk=1", video], capture_output=True, text=True)
    return float(out.stdout.strip())


def armar_filtro(tramos, zoom, ancho, alto, con_musica, vol_musica):
    n = len(tramos)
    f = [f"[0:v]split={n}" + "".join(f"[v{i}]" for i in range(n)),
         f"[0:a]asplit={n}" + "".join(f"[a{i}]" for i in range(n))]
    for i, (a, b) in enumerate(tramos):
        z = zoom if (zoom and i % 2 == 1) else 1.0  # zoom alternado en cada corte (jump cut)
        zf = f",scale=iw*{z}:-2,crop=iw/{z}:ih/{z}" if z != 1.0 else ""
        f.append(f"[v{i}]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS{zf},"
                 f"crop='min(iw,ih*{ancho}/{alto})':'min(ih,iw*{alto}/{ancho})',"
                 f"scale={ancho}:{alto},setsar=1[c{i}]")
        f.append(f"[a{i}]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS[d{i}]")
    f.append("".join(f"[c{i}][d{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[vc][ac]")
    f.append("[vc]ass=subs.ass[vout]")
    if con_musica:
        f.append(f"[1:a]volume={vol_musica}[m]")
        f.append("[ac][m]amix=inputs=2:duration=first:normalize=0[aout]")
    else:
        f.append("[ac]anull[aout]")
    return ";\n".join(f)


def render(video, salida, musica, filtro, tmp, gpu):
    with open(os.path.join(tmp, "filtro.txt"), "w", encoding="utf-8") as fh:
        fh.write(filtro)
    entrada = ["-i", video]
    if musica:
        entrada += ["-stream_loop", "-1", "-i", musica]
    codecs = [["-c:v", "h264_nvenc", "-preset", "p5", "-cq", "21"]] if gpu else []
    codecs.append(["-c:v", "libx264", "-preset", "veryfast", "-crf", "20"])
    for c in codecs:
        cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *entrada,
               "-filter_complex_script", "filtro.txt", "-map", "[vout]", "-map", "[aout]",
               *c, "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
               "-movflags", "+faststart", salida]
        print(f"> Renderizando con {c[1]}...")
        r = subprocess.run(cmd, cwd=tmp)
        if r.returncode == 0:
            return
        if c[1] == "h264_nvenc":
            print("  No se pudo usar la GPU para exportar. Sigo con la CPU.")
    sys.exit("Error: ffmpeg no pudo renderizar el video.")


# ---------- Principal ----------

def main():
    p = argparse.ArgumentParser(description="Edita un video crudo y lo convierte en reel.")
    p.add_argument("video")
    p.add_argument("-o", "--salida", help="archivo de salida (por defecto: <video>_reel.mp4)")
    p.add_argument("--modelo", default="small", help="tiny, base, small, medium (default: small)")
    p.add_argument("--idioma", default="es")
    p.add_argument("--gpu", action="store_true", help="usar la placa NVIDIA (Whisper y exportación)")
    p.add_argument("--pausa", type=float, default=0.35, help="silencios más largos que esto se cortan (seg)")
    p.add_argument("--margen", type=float, default=0.08, help="aire antes y después de cada frase (seg)")
    p.add_argument("--zoom", type=float, default=1.12, help="zoom alternado por corte, 1 = sin zoom")
    p.add_argument("--color", default="FFE600", help="color de la palabra activa, en hex RRGGBB")
    p.add_argument("--palabras", type=int, default=3, help="palabras por subtítulo")
    p.add_argument("--musica", help="mp3/wav de fondo (opcional)")
    p.add_argument("--vol-musica", type=float, default=0.10)
    p.add_argument("--horizontal", action="store_true", help="exportar 1920x1080 en vez de vertical")
    a = p.parse_args()

    if not shutil.which("ffmpeg"):
        sys.exit("Falta ffmpeg. Instalalo (ver README) y volvé a probar.")
    video = os.path.abspath(a.video)
    salida = os.path.abspath(a.salida or os.path.splitext(video)[0] + "_reel.mp4")
    musica = os.path.abspath(a.musica) if a.musica else None
    ancho, alto = (1920, 1080) if a.horizontal else (1080, 1920)

    dur = duracion_video(video)
    palabras = transcribir(video, a.modelo, a.gpu, a.idioma)
    if not palabras:
        sys.exit("No se detectó voz en el video.")
    tramos = tramos_con_voz(palabras, a.pausa, a.margen, dur)
    nuevas, dur_final = mover_al_nuevo_tiempo(palabras, tramos)

    tmp = tempfile.mkdtemp(prefix="reel_")
    try:
        escribir_ass(nuevas, os.path.join(tmp, "subs.ass"), a.color.lstrip("#").upper(), a.palabras, ancho, alto)
        filtro = armar_filtro(tramos, a.zoom, ancho, alto, bool(musica), a.vol_musica)
        render(video, salida, musica, filtro, tmp, a.gpu)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print(f"\nListo: {salida}")
    print(f"Duración: {dur:.1f}s -> {dur_final:.1f}s ({dur - dur_final:.1f}s de silencios eliminados, {len(tramos)} cortes)")


if __name__ == "__main__":
    main()
