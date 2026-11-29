// Copia @ffmpeg/ffmpeg (ESM) a /public para cargarlo en tiempo de ejecución sin pasar por el bundler
// (su worker interno no es compatible con Turbopack).
import { cpSync, mkdirSync } from "node:fs";
mkdirSync("public/ffmpeg", { recursive: true });
cpSync("node_modules/@ffmpeg/ffmpeg/dist/esm", "public/ffmpeg", {
  recursive: true,
  filter: (src) => !src.endsWith(".d.ts") && !src.endsWith(".d.mts"),
});
