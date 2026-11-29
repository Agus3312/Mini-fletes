import type { Caption, FilterPreset, Project, Segment } from "./types";

export const uid = () => Math.random().toString(36).slice(2, 10);
const EPS = 0.04;

export function newProject(duration: number): Project {
  return {
    duration,
    segments: [{ id: uid(), start: 0, end: duration, speed: 1 }],
    overlays: [],
    captions: [],
    captionsEnabled: false,
    clips: [],
    filter: "none",
    aspect: "original",
  };
}

const clean = (segs: Segment[]) =>
  segs.filter((s) => s.end - s.start > EPS).sort((a, b) => a.start - b.start);

/** Elimina el rango [a,b] (tiempo original). */
export function cutRange(segs: Segment[], a: number, b: number): Segment[] {
  if (b <= a) return segs;
  const out: Segment[] = [];
  for (const s of segs) {
    if (s.end <= a || s.start >= b) out.push(s);
    else {
      if (s.start < a) out.push({ ...s, id: uid(), end: a });
      if (s.end > b) out.push({ ...s, id: uid(), start: b });
    }
  }
  return clean(out);
}

/** Conserva sólo los rangos indicados. */
export function keepOnly(segs: Segment[], ranges: { start: number; end: number }[]): Segment[] {
  const out: Segment[] = [];
  for (const r of ranges) {
    for (const s of segs) {
      const st = Math.max(s.start, r.start);
      const en = Math.min(s.end, r.end);
      if (en - st > EPS) out.push({ ...s, id: uid(), start: st, end: en });
    }
  }
  return clean(out);
}

/** Divide en t. */
export function splitAt(segs: Segment[], t: number): Segment[] {
  const out: Segment[] = [];
  for (const s of segs) {
    if (t > s.start + EPS && t < s.end - EPS) {
      out.push({ ...s, id: uid(), end: t }, { ...s, id: uid(), start: t });
    } else out.push(s);
  }
  return out;
}

/** Cambia la velocidad del rango [a,b]. */
export function setSpeed(segs: Segment[], a: number, b: number, factor: number): Segment[] {
  const f = Math.min(4, Math.max(0.25, factor));
  let s2 = splitAt(splitAt(segs, a), b);
  s2 = s2.map((s) => (s.start >= a - EPS && s.end <= b + EPS ? { ...s, speed: f } : s));
  return s2;
}

export function outputDuration(segs: Segment[]) {
  return segs.reduce((acc, s) => acc + (s.end - s.start) / s.speed, 0);
}

export function segmentAt(segs: Segment[], t: number) {
  return segs.find((s) => t >= s.start - 0.001 && t < s.end);
}

export function nextSegment(segs: Segment[], t: number) {
  return segs.find((s) => s.start >= t);
}

/** Parte subtítulos largos en trozos cortos (máx. N palabras). */
export function splitCaptions(chunks: Caption[], maxWords = 6): Caption[] {
  const out: Caption[] = [];
  for (const c of chunks) {
    const words = c.text.trim().split(/\s+/).filter(Boolean);
    if (!words.length) continue;
    const dur = Math.max(0.1, c.end - c.start);
    const pieces = Math.ceil(words.length / maxWords);
    for (let i = 0; i < pieces; i++) {
      const w = words.slice(i * maxWords, (i + 1) * maxWords);
      out.push({
        start: c.start + (dur * i) / pieces,
        end: c.start + (dur * (i + 1)) / pieces,
        text: w.join(" "),
      });
    }
  }
  return out;
}

export const FILTERS: Record<FilterPreset, { label: string; css: string; ff: string }> = {
  none: { label: "Original", css: "none", ff: "" },
  bw: { label: "Blanco y negro", css: "grayscale(1) contrast(1.05)", ff: "hue=s=0,eq=contrast=1.05" },
  vivid: { label: "Vívido", css: "saturate(1.5) contrast(1.1)", ff: "eq=saturation=1.5:contrast=1.1" },
  warm: { label: "Cálido", css: "sepia(0.25) saturate(1.2)", ff: "colorbalance=rm=0.1:gm=0.03:bm=-0.1,eq=saturation=1.15" },
  cool: { label: "Frío", css: "hue-rotate(-12deg) saturate(1.05) brightness(1.02)", ff: "colorbalance=rm=-0.08:bm=0.1" },
  cinematic: { label: "Cine", css: "contrast(1.15) saturate(0.85) brightness(0.97)", ff: "eq=contrast=1.15:saturation=0.85:brightness=-0.03" },
};

export const fmt = (t: number) => {
  const m = Math.floor(t / 60);
  const s = t - m * 60;
  return `${m}:${s.toFixed(1).padStart(4, "0")}`;
};
