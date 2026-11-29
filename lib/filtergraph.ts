import { FILTERS } from "./timeline";
import type { Project, TextPosition } from "./types";

export type TextFile = { name: string; content: string };

const atempoChain = (speed: number) => {
  const parts: string[] = [];
  let s = speed;
  while (s > 2) { parts.push("atempo=2"); s /= 2; }
  while (s < 0.5) { parts.push("atempo=0.5"); s /= 0.5; }
  parts.push(`atempo=${s.toFixed(4)}`);
  return parts.join(",");
};

/** Corta el texto en líneas (drawtext no hace salto de línea automático). */
export function wrap(text: string, maxChars: number) {
  return text
    .split("\n")
    .map((line) => {
      const out: string[] = [];
      let cur = "";
      for (const w of line.split(/\s+/).filter(Boolean)) {
        if (cur && (cur + " " + w).length > maxChars) { out.push(cur); cur = w; }
        else cur = cur ? cur + " " + w : w;
      }
      if (cur) out.push(cur);
      return out.join("\n");
    })
    .join("\n");
}

const even = (n: number) => Math.max(2, Math.round(n / 2) * 2);

/** Tamaño de salida (alto máx. 720 para que la exportación en el navegador sea rápida). */
export function outputSize(srcW: number, srcH: number, aspect: Project["aspect"]) {
  const scale = Math.min(1, 720 / Math.min(srcW, srcH));
  const w = even(srcW * scale);
  const h = even(srcH * scale);
  const ratio = aspect === "9:16" ? 9 / 16 : aspect === "1:1" ? 1 : aspect === "16:9" ? 16 / 9 : w / h;
  let cw = w, ch = h;
  if (w / h > ratio) cw = even(h * ratio);
  else ch = even(w / ratio);
  return { w, h, cw, ch };
}

const yExpr = (p: TextPosition, isCaption: boolean) =>
  p === "top" ? "h*0.08" : p === "center" ? "(h-text_h)/2" : isCaption ? "h*0.78-text_h/2" : "h*0.88-text_h";

/**
 * Arma el filter_complex de ffmpeg. Los textos se dibujan por segmento usando tiempo original
 * (antes del setpts), así coinciden exactamente con la vista previa.
 */
export function buildFilterGraph(
  p: Project,
  srcW: number,
  srcH: number,
  hasAudio: boolean,
  fontPath = "/font.ttf",
) {
  const { w, h, cw, ch } = outputSize(srcW, srcH, p.aspect);
  const files: TextFile[] = [];
  const texts = [
    ...p.overlays.map((o) => ({ ...o, caption: false })),
    ...(p.captionsEnabled
      ? p.captions.map((c, i) => ({ id: `c${i}`, text: c.text, start: c.start, end: c.end, position: "bottom" as TextPosition, caption: true }))
      : []),
  ];
  texts.forEach((t, i) => {
    const size = Math.round(ch * (t.caption ? 0.055 : 0.07));
    files.push({ name: `/t${i}.txt`, content: wrap(t.text, Math.max(8, Math.floor((cw * 0.9) / (size * 0.62)))) });
  });

  const look = FILTERS[p.filter].ff;
  const chains: string[] = [];
  const labels: string[] = [];
  p.segments.forEach((s, i) => {
    const v: string[] = [
      `trim=start=${s.start.toFixed(3)}:end=${s.end.toFixed(3)}`,
      `scale=${w}:${h}`,
      `crop=${cw}:${ch}`,
    ];
    if (look) v.push(look);
    texts.forEach((t, ti) => {
      if (t.end <= s.start || t.start >= s.end) return;
      const size = Math.round(ch * (t.caption ? 0.055 : 0.07));
      v.push(
        `drawtext=fontfile=${fontPath}:textfile=/t${ti}.txt:expansion=none:fontsize=${size}:fontcolor=${t.caption ? "yellow" : "white"}` +
          `:borderw=${Math.max(2, Math.round(size / 12))}:bordercolor=black:x=(w-text_w)/2:y=${yExpr(t.position, t.caption)}` +
          `:enable='between(t,${t.start.toFixed(3)},${t.end.toFixed(3)})'`,
      );
    });
    v.push(`setpts=(PTS-STARTPTS)/${s.speed}`, "fps=30", "setsar=1");
    chains.push(`[0:v]${v.join(",")}[v${i}]`);
    if (hasAudio) {
      chains.push(
        `[0:a]atrim=start=${s.start.toFixed(3)}:end=${s.end.toFixed(3)},asetpts=PTS-STARTPTS,${atempoChain(s.speed)},aresample=44100[a${i}]`,
      );
      labels.push(`[v${i}][a${i}]`);
    } else labels.push(`[v${i}]`);
  });
  const n = p.segments.length;
  chains.push(`${labels.join("")}concat=n=${n}:v=1:a=${hasAudio ? 1 : 0}${hasAudio ? "[v][a]" : "[v]"}`);
  return { graph: chains.join(";"), files, width: cw, height: ch };
}

export function ffmpegArgs(graph: string, hasAudio: boolean, input = "input", output = "out.mp4") {
  return [
    "-i", input,
    "-filter_complex", graph,
    "-map", "[v]",
    ...(hasAudio ? ["-map", "[a]", "-c:a", "aac", "-b:a", "128k"] : []),
    "-c:v", "libx264", "-preset", "ultrafast", "-crf", "26", "-pix_fmt", "yuv420p",
    "-movflags", "+faststart",
    output,
  ];
}
