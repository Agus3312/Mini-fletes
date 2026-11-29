// Transcripción local con Whisper (corre en el navegador, sin enviar el audio a ningún servidor).
import { pipeline, type AutomaticSpeechRecognitionPipeline } from "@huggingface/transformers";

let asr: AutomaticSpeechRecognitionPipeline | null = null;

type Msg = { audio: Float32Array; language: string | null; model: string };

const ctx = self as unknown as { postMessage: (m: unknown) => void; onmessage: ((e: MessageEvent<Msg>) => void) | null };

ctx.onmessage = async (e: MessageEvent<Msg>) => {
  const { audio, language, model } = e.data;
  try {
    if (!asr) {
      const files: Record<string, number> = {};
      asr = (await pipeline("automatic-speech-recognition", model, {
        dtype: "q8",
        progress_callback: (p: { status: string; file?: string; loaded?: number; total?: number }) => {
          if (p.status === "progress" && p.file && p.total) {
            files[p.file] = (p.loaded ?? 0) / p.total;
            const vals = Object.values(files);
            ctx.postMessage({ type: "load", progress: vals.reduce((a, b) => a + b, 0) / vals.length });
          }
        },
      })) as AutomaticSpeechRecognitionPipeline;
    }
    ctx.postMessage({ type: "status", text: "Transcribiendo…" });
    const out = await asr(audio, {
      language: language ?? undefined,
      task: "transcribe",
      return_timestamps: true,
      chunk_length_s: 30,
      stride_length_s: 5,
    });
    const res = Array.isArray(out) ? out[0] : out;
    const chunks = (res.chunks ?? []).map((c: { timestamp: [number, number | null]; text: string }) => ({
      start: c.timestamp[0],
      end: c.timestamp[1] ?? c.timestamp[0] + 2,
      text: c.text.trim(),
    }));
    ctx.postMessage({ type: "done", chunks });
  } catch (err) {
    ctx.postMessage({ type: "error", message: String((err as Error)?.message ?? err) });
  }
};
