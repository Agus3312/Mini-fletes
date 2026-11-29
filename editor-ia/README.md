# Editor de reels con IA

Convierte un video crudo en un reel listo para publicar:

- **Corta los silencios** y las pausas largas.
- **Pone subtítulos palabra por palabra**: la palabra que se dice se resalta en amarillo.
- **Hace zoom alternado** en cada corte (jump cut), para que tenga ritmo.
- **Lo pasa a vertical** 1080×1920.
- **Música de fondo** opcional.

Todo es gratis y corre en tu PC, sin marca de agua y sin límite de videos.

## Instalación en Windows (una sola vez)

1. **Python 3.11 o 3.12**: bajalo de python.org. Al instalar, marcá **"Add Python to PATH"**.
2. **ffmpeg**: abrí PowerShell y ejecutá:
   ```
   winget install Gyan.FFmpeg
   ```
3. **Librerías**: en PowerShell, dentro de esta carpeta, ejecutá:
   ```
   pip install -r requirements.txt
   ```
4. **Para usar la GTX 1050 Ti**:
   - **Para exportar**: alcanza con tener el driver de NVIDIA actualizado.
   - **Para Whisper**: hacen falta las librerías CUDA 12 (cuBLAS y cuDNN 9). La forma más simple es bajar el paquete *"cuBLAS.and.cuDNN_CUDA12_win"* de la página de releases de `Purfview/whisper-standalone-win` en GitHub y copiar los `.dll` a esta carpeta.
   - Si no están, el programa usa la CPU solo, sin error (más lento).

La primera vez descarga el modelo de Whisper (unos 500 MB para `small`).

## Uso

La forma más fácil: **arrastrá el video encima de `editar.bat`**. Se crea `tuvideo_reel.mp4` al lado del original.

Por consola:
```
python editar.py video.mp4 --gpu
python editar.py video.mp4 --gpu --musica fondo.mp3
python editar.py video.mp4 --gpu --color 00E5FF --palabras 2 --pausa 0.25
```

| Opción | Qué hace | Por defecto |
|---|---|---|
| `--gpu` | Usa la placa NVIDIA | apagado |
| `--modelo` | `tiny`, `base`, `small` o `medium` (más grande: más preciso y más lento) | `small` |
| `--pausa` | Silencios más largos que esto se cortan, en segundos | `0.35` |
| `--zoom` | Zoom en cada corte; `1` lo desactiva | `1.12` |
| `--color` | Color de la palabra activa, en hex | `FFE600` (amarillo) |
| `--palabras` | Palabras por subtítulo | `3` |
| `--musica` / `--vol-musica` | Música de fondo y su volumen | ninguna / `0.10` |
| `--horizontal` | Exporta 1920×1080 en vez de vertical | apagado |

**Con la 1050 Ti**: usá `small`, que es rápido y anda bien en español. `medium` es más preciso pero tarda unas 2 o 3 veces más. Un reel de 1 minuto lleva más o menos 1 minuto en total.

## Consejos

- Grabá con buen audio: Whisper se equivoca menos y los cortes salen más prolijos.
- Revisá los subtítulos antes de entregar. Si hay errores en nombres propios, repasalos en CapCut.
- Usá **el mismo estilo** (color, palabras, zoom) con cada cliente: es tu marca de editor.
