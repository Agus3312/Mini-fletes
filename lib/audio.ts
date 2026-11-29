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
