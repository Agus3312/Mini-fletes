"use client";
import type { FFmpeg } from "@ffmpeg/ffmpeg";
import { fetchFile, toBlobURL } from "@ffmpeg/util";
import { buildFilterGraph, ffmpegArgs } from "./filtergraph";
import type { Project } from "./types";

let ffmpeg: FFmpeg | null = null;

async function load(onLog?: (m: string) => void) {
  if (ffmpeg) return ffmpeg;
  // Se carga desde /public/ffmpeg (ver scripts/copy-ffmpeg.mjs) para que su worker funcione.
  const mod = (await import(/* turbopackIgnore: true */ /* webpackIgnore: true */ "/ffmpeg/index.js" as string)) as typeof import("@ffmpeg/ffmpeg");
  const f = new mod.FFmpeg();
  if (onLog) f.on("log", ({ message }) => onLog(message));
  const base = "https://unpkg.com/@ffmpeg/core@0.12.10/dist/esm";
  await f.load({
    coreURL: await toBlobURL(`${base}/ffmpeg-core.js`, "text/javascript"),
    wasmURL: await toBlobURL(`${base}/ffmpeg-core.wasm`, "application/wasm"),
  });
  await f.writeFile("/font.ttf", await fetchFile("/fonts/DejaVuSans-Bold.ttf"));
  ffmpeg = f;
  return f;
}

export async function exportVideo(
  file: File,
  project: Project,
  srcW: number,
  srcH: number,
  hasAudio: boolean,
  onProgress: (p: number, stage: string) => void,
): Promise<Blob> {
  onProgress(0, "Cargando motor de video…");
  const f = await load();
  const progress = ({ progress }: { progress: number }) =>
    onProgress(Math.max(0, Math.min(1, progress)), "Renderizando…");
  f.on("progress", progress);
  try {
    onProgress(0, "Preparando archivo…");
    await f.writeFile("input", await fetchFile(file));
    const { graph, files } = buildFilterGraph(project, srcW, srcH, hasAudio);
    for (const t of files) await f.writeFile(t.name, new TextEncoder().encode(t.content));
    const code = await f.exec(ffmpegArgs(graph, hasAudio));
    if (code !== 0) throw new Error("ffmpeg terminó con error " + code);
    const data = (await f.readFile("out.mp4")) as Uint8Array;
    await f.deleteFile("out.mp4");
    await f.deleteFile("input");
    onProgress(1, "Listo");
    return new Blob([new Uint8Array(data)], { type: "video/mp4" });
  } finally {
    f.off("progress", progress);
  }
}
