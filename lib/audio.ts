/** Decodifica el audio del archivo a mono 16 kHz (sirve para Whisper y para detectar silencios). */
export async function decodeAudio16k(file: File): Promise<Float32Array | null> {
  try {
    const buf = await file.arrayBuffer();
    const ctx = new AudioContext({ sampleRate: 16000 });
    const audio = await ctx.decodeAudioData(buf);
    void ctx.close();
    if (audio.numberOfChannels === 1) return audio.getChannelData(0);
    const a = audio.getChannelData(0);
    const b = audio.getChannelData(1);
    const out = new Float32Array(a.length);
    for (let i = 0; i < a.length; i++) out[i] = (a[i] + b[i]) / 2;
    return out;
  } catch {
    return null; // video sin audio
  }
}

/** Detecta silencios (rangos en segundos). */
export function detectSilences(
  pcm: Float32Array,
  { sampleRate = 16000, minSilence = 0.6, thresholdDb = -38, pad = 0.12 } = {},
) {
  const win = Math.floor(sampleRate * 0.05);
  const levels: number[] = [];
  for (let i = 0; i < pcm.length; i += win) {
    let sum = 0;
    const end = Math.min(pcm.length, i + win);
    for (let j = i; j < end; j++) sum += pcm[j] * pcm[j];
    const rms = Math.sqrt(sum / Math.max(1, end - i));
    levels.push(20 * Math.log10(rms + 1e-9));
  }
  // Umbral adaptativo: el mayor entre el fijo y el ruido de fondo + 6 dB
  const sorted = [...levels].sort((a, b) => a - b);
  const floor = sorted[Math.floor(sorted.length * 0.1)] ?? -90;
  const thr = Math.max(thresholdDb, Math.min(floor + 6, -25));
  const step = win / sampleRate;
  const ranges: { start: number; end: number }[] = [];
  let s = -1;
  levels.forEach((db, i) => {
    if (db < thr) {
      if (s < 0) s = i;
    } else if (s >= 0) {
      push(s, i);
      s = -1;
    }
  });
  if (s >= 0) push(s, levels.length);
  function push(a: number, b: number) {
    const start = a * step + pad;
    const end = b * step - pad;
    if (end - start >= minSilence - 2 * pad) ranges.push({ start, end });
  }
  return ranges;
}

/**
 * Clips automáticos sin IA: elige los N tramos con más actividad sonora (voz, risas, música fuerte),
 * sin solaparse. Heurística simple basada en energía.
 */
export function loudestWindows(pcm: Float32Array, n = 3, len = 20, sampleRate = 16000) {
  const dur = pcm.length / sampleRate;
  const L = Math.min(len, dur / n);
  const step = 0.5;
  const sec: number[] = [];
  const win = Math.floor(sampleRate * step);
  for (let i = 0; i < pcm.length; i += win) {
    let sum = 0;
    const end = Math.min(pcm.length, i + win);
    for (let j = i; j < end; j++) sum += pcm[j] * pcm[j];
    sec.push(Math.sqrt(sum / Math.max(1, end - i)));
  }
  const w = Math.max(1, Math.round(L / step));
  const scores: { start: number; score: number }[] = [];
  for (let i = 0; i + w <= sec.length; i++) {
    let s = 0;
    for (let j = i; j < i + w; j++) s += sec[j];
    scores.push({ start: i * step, score: s });
  }
  scores.sort((a, b) => b.score - a.score);
  const picked: { start: number; end: number }[] = [];
  for (const c of scores) {
    if (picked.length >= n) break;
    const e = c.start + L;
    if (picked.every((p) => e <= p.start || c.start >= p.end)) picked.push({ start: c.start, end: Math.min(dur, e) });
  }
  return picked.sort((a, b) => a.start - b.start);
}
