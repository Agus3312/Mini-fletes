# Editor de video con IA

Editá videos en el navegador hablándole a la IA.

## Funciones
- **Chat con IA**: "cortá del 5 al 12", "hacé un resumen de 30 s", "quitá los silencios", "formato vertical", "poné un título"… La IA devuelve operaciones que se aplican al proyecto (con deshacer).
- **Subtítulos automáticos** con Whisper corriendo en el navegador (el audio no sale de la compu). Editables.
- **Quitar silencios** automático (análisis de audio local).
- **Timeline**: dividir (S), borrar tramo (Supr), velocidad por tramo, deshacer (Ctrl+Z).
- **Textos en pantalla**, **filtros** y **formatos** 9:16 / 1:1 / 16:9.
- **Exportar MP4** con ffmpeg.wasm (todo local, máx. 720p).

## Correr local
```bash
npm install
cp .env.example .env.local   # poner AI_GATEWAY_API_KEY
npm run dev
```
Sin clave, todo funciona salvo el chat de IA. En Vercel, AI Gateway se autentica solo (OIDC).
