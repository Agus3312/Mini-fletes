"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { decodeAudio16k, detectSilences, loudestWindows } from "@/lib/audio";
import {
  FILTERS, cutRange, fmt, keepOnly, newProject, nextSegment, outputDuration,
  segmentAt, setSpeed, splitAt, splitCaptions, uid,
} from "@/lib/timeline";
import type { AiOp, AiResponse, Aspect, Caption, FilterPreset, Project, TextPosition } from "@/lib/types";

type Msg = { role: "user" | "ai"; text: string };
type Tab = "ia" | "clips" | "texto" | "subs" | "estilo";

const SUGGESTIONS = [
  "Quitá los silencios",
  "Agregá subtítulos",
  "Hacé un resumen de 30 segundos con lo más importante",
  "Hacé 3 clips de los mejores momentos",
  "Formato vertical para Reels",
  "Poné un título llamativo al inicio",
  "Filtro cinematográfico",
];

const ASPECTS: Aspect[] = ["original", "9:16", "1:1", "16:9"];

export default function Editor() {
  const [file, setFile] = useState<File | null>(null);
  const [url, setUrl] = useState<string | null>(null);
  const [project, setProject] = useState<Project | null>(null);
  const [history, setHistory] = useState<Project[]>([]);
  const [selected, setSelected] = useState<string | null>(null);
  const [time, setTime] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [dims, setDims] = useState({ w: 16, h: 9 });
  const [tab, setTab] = useState<Tab>("ia");
  const [msgs, setMsgs] = useState<Msg[]>([
    { role: "ai", text: "Decime qué querés hacer con tu video: cortar, resumir, subtitular, quitar silencios, poner textos, cambiar formato…" },
  ]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState<string | null>(null);
  const [lang, setLang] = useState<string>("spanish");
  const [exporting, setExporting] = useState<{ p: number; stage: string } | null>(null);
  const [output, setOutput] = useState<string | null>(null);
  const [clipOutputs, setClipOutputs] = useState<{ title: string; url: string }[]>([]);

  const videoRef = useRef<HTMLVideoElement>(null);
  const projectRef = useRef<Project | null>(null);
  const pcmRef = useRef<Float32Array | null | undefined>(undefined);
  const workerRef = useRef<Worker | null>(null);
  const chatEnd = useRef<HTMLDivElement>(null);
  projectRef.current = project;

  // ---------- Proyecto / historial ----------
  const commit = useCallback((next: Project) => {
    setProject((prev) => {
      if (prev) setHistory((h) => [...h.slice(-49), prev]);
      return next;
    });
  }, []);

  const undo = useCallback(() => {
    setHistory((h) => {
      if (!h.length) return h;
      setProject(h[h.length - 1]);
      return h.slice(0, -1);
    });
  }, []);

  function loadFile(f: File) {
    if (!f.type.startsWith("video/")) return;
    if (url) URL.revokeObjectURL(url);
    setFile(f);
    setUrl(URL.createObjectURL(f));
    setProject(null);
    setHistory([]);
    setOutput(null);
    pcmRef.current = undefined;
  }

  async function getPcm() {
    if (pcmRef.current === undefined && file) {
      setBusy("Analizando audio…");
      pcmRef.current = await decodeAudio16k(file);
      setBusy(null);
    }
    return pcmRef.current ?? null;
  }

  // ---------- Reproducción saltando los tramos cortados ----------
  useEffect(() => {
    let raf = 0;
    const tick = () => {
      const v = videoRef.current;
      const p = projectRef.current;
      if (v && p) {
        const t = v.currentTime;
        if (!v.paused) {
          const seg = segmentAt(p.segments, t);
          if (!seg) {
            const nx = nextSegment(p.segments, t);
            if (nx) v.currentTime = nx.start;
            else {
              v.pause();
              v.currentTime = p.segments[0]?.start ?? 0;
            }
          } else if (v.playbackRate !== seg.speed) v.playbackRate = seg.speed;
        }
        setTime(t);
      }
      raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, []);

  const togglePlay = useCallback(() => {
    const v = videoRef.current;
    const p = projectRef.current;
    if (!v || !p) return;
    if (v.paused) {
      if (!segmentAt(p.segments, v.currentTime)) {
        const nx = nextSegment(p.segments, v.currentTime) ?? p.segments[0];
        if (nx) v.currentTime = nx.start;
      }
      void v.play();
    } else v.pause();
  }, []);

  // ---------- Herramientas manuales ----------
  const split = useCallback(() => {
    const p = projectRef.current;
    if (p) commit({ ...p, segments: splitAt(p.segments, videoRef.current?.currentTime ?? 0) });
  }, [commit]);

  const removeSelected = useCallback(() => {
    const p = projectRef.current;
    if (!p || !selected) return;
    commit({ ...p, segments: p.segments.filter((s) => s.id !== selected) });
    setSelected(null);
  }, [commit, selected]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const tag = (e.target as HTMLElement)?.tagName;
      if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
      if (e.code === "Space") { e.preventDefault(); togglePlay(); }
      else if (e.key === "s" || e.key === "S") split();
      else if (e.key === "Delete" || e.key === "Backspace") removeSelected();
      else if ((e.ctrlKey || e.metaKey) && e.key === "z") { e.preventDefault(); undo(); }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [togglePlay, split, removeSelected, undo]);

  // ---------- Transcripción (Whisper local) ----------
  async function transcribe(): Promise<Caption[] | null> {
    const pcm = await getPcm();
    if (!pcm) {
      setMsgs((m) => [...m, { role: "ai", text: "Este video no tiene audio para transcribir." }]);
      return null;
    }
    setBusy("Descargando modelo de transcripción (sólo la 1ª vez)…");
    if (!workerRef.current) {
      workerRef.current = new Worker(new URL("../lib/whisper.worker.ts", import.meta.url), { type: "module" });
    }
    const w = workerRef.current;
    return new Promise((resolve) => {
      w.onmessage = (e) => {
        const d = e.data;
        if (d.type === "load") setBusy(`Descargando modelo… ${Math.round(d.progress * 100)}%`);
        else if (d.type === "status") setBusy(d.text);
        else if (d.type === "done") {
          setBusy(null);
          resolve(splitCaptions(d.chunks as Caption[]));
        } else if (d.type === "error") {
          setBusy(null);
          setMsgs((m) => [...m, { role: "ai", text: "Error al transcribir: " + d.message }]);
          resolve(null);
        }
      };
      w.postMessage({ audio: pcm, language: lang === "auto" ? null : lang, model: "onnx-community/whisper-base" });
    });
  }

  async function runTranscribe() {
    const caps = await transcribe();
    const p = projectRef.current;
    if (caps && p) commit({ ...p, captions: caps, captionsEnabled: true });
  }

  async function removeSilences(p: Project, minSilence = 0.6): Promise<Project> {
    const pcm = await getPcm();
    if (!pcm) return p;
    let segs = p.segments;
    for (const r of detectSilences(pcm, { minSilence })) segs = cutRange(segs, r.start, r.end);
    return { ...p, segments: segs };
  }

  // ---------- IA ----------
  async function applyOps(ops: AiOp[]) {
    let p: Project | null = projectRef.current;
    if (!p) return;
    for (const op of ops) {
      const a: number = op.start ?? 0;
      const b: number = op.end ?? p.duration;
      switch (op.type) {
        case "cut": p = { ...p, segments: cutRange(p.segments, a, b) }; break;
        case "keep_only":
          if (op.ranges?.length) p = { ...p, segments: keepOnly(p.segments, op.ranges) };
          break;
        case "speed": p = { ...p, segments: setSpeed(p.segments, a, b, op.factor ?? 1) }; break;
        case "add_text":
          if (op.text) p = { ...p, overlays: [...p.overlays, { id: uid(), text: op.text, start: a, end: op.end ?? Math.min(p.duration, a + 3), position: op.position ?? "top" }] };
          break;
        case "clear_texts": p = { ...p, overlays: [] }; break;
        case "filter": p = { ...p, filter: op.filter ?? "none" }; break;
        case "aspect": p = { ...p, aspect: op.aspect ?? "original" }; break;
        case "remove_silences": p = await removeSilences(p, op.minSilence ?? 0.6); break;
        case "captions": p = { ...p, captionsEnabled: op.enabled ?? true }; break;
        case "transcribe":
          if (!p.captions.length) {
            const caps = await transcribe();
            if (caps) p = { ...p, captions: caps, captionsEnabled: true };
          }
          break;
        case "clips":
          if (op.ranges?.length)
            p = { ...p, clips: op.ranges.map((r, i) => ({ id: uid(), start: Math.max(0, r.start), end: Math.min(p!.duration, r.end), title: r.title || `Clip ${i + 1}` })) };
          break;
        case "reset": p = newProject(p.duration); break;
      }
    }
    commit(p);
  }

  async function ask(text: string) {
    const p = projectRef.current;
    if (!text.trim() || !p || busy) return;
    setInput("");
    setMsgs((m) => [...m, { role: "user", text }]);
    setBusy("La IA está pensando…");
    try {
      const context = {
        duracionOriginal: +p.duration.toFixed(2),
        duracionEditada: +outputDuration(p.segments).toFixed(2),
        tramosConservados: p.segments.map((s) => ({ start: +s.start.toFixed(2), end: +s.end.toFixed(2), speed: s.speed })),
        textos: p.overlays.map(({ text, start, end, position }) => ({ text, start, end, position })),
        filtro: p.filter,
        formato: p.aspect,
        subtitulosVisibles: p.captionsEnabled,
        tieneAudio: pcmRef.current !== null,
        cursor: +(videoRef.current?.currentTime ?? 0).toFixed(2),
        transcripcion: p.captions.length
          ? p.captions.map((c) => `[${c.start.toFixed(1)}-${c.end.toFixed(1)}] ${c.text}`).join("\n")
          : null,
      };
      const res = await fetch("/api/ai", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ instruction: text, context }),
      });
      const data = (await res.json()) as AiResponse & { error?: string };
      setBusy(null);
      if (!res.ok || data.error) throw new Error(data.error ?? "Error de IA");
      setMsgs((m) => [...m, { role: "ai", text: data.reply }]);
      await applyOps(data.ops);
      if (data.ops.some((o) => o.type === "clips")) setTab("clips");
    } catch (e) {
      setBusy(null);
      setMsgs((m) => [...m, { role: "ai", text: "⚠️ " + (e as Error).message }]);
    }
  }

  useEffect(() => {
    chatEnd.current?.scrollIntoView({ behavior: "smooth" });
  }, [msgs]);

  // ---------- Exportar ----------
  async function doExport() {
    if (!file || !project) return;
    setOutput(null);
    setExporting({ p: 0, stage: "Iniciando…" });
    try {
      const pcm = await getPcm();
      const { exportVideo } = await import("@/lib/exporter");
      const blob = await exportVideo(file, project, dims.w, dims.h, pcm !== null, (p, stage) => setExporting({ p, stage }));
      setOutput(URL.createObjectURL(blob));
    } catch (e) {
      setMsgs((m) => [...m, { role: "ai", text: "⚠️ Error al exportar: " + (e as Error).message }]);
    } finally {
      setExporting(null);
    }
  }

  async function autoClips(n = 3) {
    const p = projectRef.current;
    const pcm = await getPcm();
    if (!p) return;
    if (!pcm) {
      setMsgs((m) => [...m, { role: "ai", text: "El video no tiene audio: marcá los clips a mano." }]);
      return;
    }
    const len = p.duration > 180 ? 30 : p.duration > 60 ? 20 : 10;
    commit({ ...p, clips: loudestWindows(pcm, n, len).map((r, i) => ({ id: uid(), ...r, title: `Clip ${i + 1}` })) });
  }

  async function exportClips() {
    const p = projectRef.current;
    if (!file || !p?.clips.length) return;
    setClipOutputs([]);
    try {
      const pcm = await getPcm();
      const { exportVideo } = await import("@/lib/exporter");
      for (const [i, c] of p.clips.entries()) {
        const segs = keepOnly(p.segments, [c]);
        if (!segs.length) continue;
        const blob = await exportVideo(file, { ...p, segments: segs }, dims.w, dims.h, pcm !== null, (pr, stage) =>
          setExporting({ p: pr, stage: `Clip ${i + 1}/${p.clips.length}: ${stage}` }),
        );
        const url = URL.createObjectURL(blob);
        setClipOutputs((o) => [...o, { title: c.title, url }]);
      }
    } catch (e) {
      setMsgs((m) => [...m, { role: "ai", text: "⚠️ Error al exportar clips: " + (e as Error).message }]);
    } finally {
      setExporting(null);
    }
  }

  // ---------- Render ----------
  const ratio = useMemo(() => {
    if (!project || project.aspect === "original") return dims.w / dims.h;
    const [a, b] = project.aspect.split(":").map(Number);
    return a / b;
  }, [project, dims]);

  if (!url) return <UploadScreen onFile={loadFile} />;

  const dur = project?.duration ?? 1;
  const pct = (t: number) => `${(t / dur) * 100}%`;
  const activeTexts = project?.overlays.filter((o) => time >= o.start && time < o.end) ?? [];
  const activeCap = project?.captionsEnabled ? project.captions.find((c) => time >= c.start && time < c.end) : undefined;

  return (
    <div className="flex min-h-screen flex-col bg-neutral-950 text-neutral-100">
      <header className="flex flex-wrap items-center gap-3 border-b border-neutral-800 px-4 py-3">
        <span className="text-lg font-black tracking-tight">
          <span className="text-yellow-400">▶</span> Editor IA
        </span>
        <span className="truncate text-sm text-neutral-400">{file?.name}</span>
        <div className="ml-auto flex items-center gap-2">
          <button className="btn-ghost" onClick={undo} disabled={!history.length}>↶ Deshacer</button>
          <label className="btn-ghost cursor-pointer">
            Cambiar video
            <input type="file" accept="video/*" hidden onChange={(e) => e.target.files?.[0] && loadFile(e.target.files[0])} />
          </label>
          <button className="btn-primary" onClick={doExport} disabled={!!exporting || !project}>
            {exporting ? `${exporting.stage} ${Math.round(exporting.p * 100)}%` : "Exportar MP4"}
          </button>
        </div>
      </header>

      <div className="grid flex-1 gap-4 p-4 lg:grid-cols-[1fr_380px]">
        {/* Columna principal */}
        <div className="flex min-w-0 flex-col gap-4">
          <div className="flex justify-center rounded-xl bg-black p-3">
            <div
              className="relative overflow-hidden rounded-lg bg-black [container-type:size]"
              style={{ aspectRatio: ratio, width: `min(100%, calc(58vh * ${ratio}))` }}
            >
              <video
                ref={videoRef}
                src={url}
                className="absolute inset-0 h-full w-full object-cover"
                style={{ filter: project ? FILTERS[project.filter].css : "none" }}
                onLoadedMetadata={(e) => {
                  const v = e.currentTarget;
                  setDims({ w: v.videoWidth || 16, h: v.videoHeight || 9 });
                  if (!projectRef.current) setProject(newProject(v.duration));
                }}
                onPlay={() => setPlaying(true)}
                onPause={() => setPlaying(false)}
                onClick={togglePlay}
                playsInline
              />
              {activeTexts.map((o) => (
                <div key={o.id} className={`video-text ${posClass(o.position)}`} style={{ fontSize: "7cqh" }}>{o.text}</div>
              ))}
              {activeCap && (
                <div className="video-text top-[78%] -translate-y-1/2 text-yellow-300" style={{ fontSize: "5.5cqh" }}>
                  {activeCap.text}
                </div>
              )}
            </div>
          </div>

          {/* Controles */}
          {project && (
            <div className="flex flex-wrap items-center gap-2 text-sm">
              <button className="btn-primary w-24" onClick={togglePlay}>{playing ? "❚❚ Pausa" : "▶ Play"}</button>
              <span className="font-mono text-neutral-300">{fmt(time)} / {fmt(dur)}</span>
              <span className="text-neutral-500">· resultado: {fmt(outputDuration(project.segments))}</span>
              <div className="ml-auto flex flex-wrap gap-2">
                <button className="btn-ghost" onClick={split} title="Tecla S">✂ Dividir</button>
                <button className="btn-ghost" onClick={removeSelected} disabled={!selected} title="Supr">🗑 Borrar tramo</button>
                <select
                  className="input w-auto"
                  disabled={!selected}
                  value={project.segments.find((s) => s.id === selected)?.speed ?? 1}
                  onChange={(e) => commit({ ...project, segments: project.segments.map((s) => (s.id === selected ? { ...s, speed: +e.target.value } : s)) })}
                >
                  {[0.25, 0.5, 0.75, 1, 1.25, 1.5, 2, 3, 4].map((v) => <option key={v} value={v}>{v}x</option>)}
                </select>
              </div>
            </div>
          )}

          {/* Timeline */}
          {project && (
            <div
              className="relative select-none rounded-xl border border-neutral-800 bg-neutral-900 p-3"
              onMouseDown={(e) => {
                const r = e.currentTarget.querySelector("[data-track]")!.getBoundingClientRect();
                const t = Math.max(0, Math.min(dur, ((e.clientX - r.left) / r.width) * dur));
                if (videoRef.current) videoRef.current.currentTime = t;
              }}
            >
              <div data-track className="relative h-14 rounded bg-neutral-800/60 [background-image:repeating-linear-gradient(45deg,transparent_0_6px,#ffffff08_6px_12px)]">
                {project.segments.map((s) => (
                  <div
                    key={s.id}
                    onMouseDown={() => setSelected(s.id)}
                    className={`absolute inset-y-0 cursor-pointer overflow-hidden rounded border-2 px-1 text-[10px] font-bold text-black ${s.id === selected ? "border-white bg-yellow-300" : "border-yellow-600 bg-yellow-400/90 hover:bg-yellow-300"}`}
                    style={{ left: pct(s.start), width: pct(s.end - s.start) }}
                  >
                    {s.speed !== 1 && `${s.speed}x`}
                  </div>
                ))}
              </div>
              <div className="relative mt-1 h-3">
                {project.overlays.map((o) => (
                  <div key={o.id} title={o.text} className="absolute inset-y-0 rounded bg-sky-500/80" style={{ left: pct(o.start), width: pct(o.end - o.start) }} />
                ))}
              </div>
              {project.clips.length > 0 && (
                <div className="relative mt-1 h-3">
                  {project.clips.map((c) => (
                    <div key={c.id} title={c.title} className="absolute inset-y-0 rounded bg-emerald-500/80" style={{ left: pct(c.start), width: pct(c.end - c.start) }} />
                  ))}
                </div>
              )}
              {project.captionsEnabled && (
                <div className="relative mt-1 h-2">
                  {project.captions.map((c, i) => (
                    <div key={i} className="absolute inset-y-0 rounded-sm bg-yellow-200/40" style={{ left: pct(c.start), width: pct(c.end - c.start) }} />
                  ))}
                </div>
              )}
              <div className="pointer-events-none absolute inset-y-1 w-0.5 bg-red-500" style={{ left: `calc(12px + (100% - 24px) * ${time / dur})` }} />
              <div className="mt-2 flex justify-between text-[10px] text-neutral-500">
                <span>0:00</span>
                <span>Amarillo = se conserva · rayado = cortado · azul = textos · verde = clips · Click para mover · S dividir · Supr borrar · Ctrl+Z deshacer</span>
                <span>{fmt(dur)}</span>
              </div>
            </div>
          )}

          {output && (
            <div className="rounded-xl border border-yellow-500/40 bg-neutral-900 p-4">
              <div className="mb-2 flex items-center gap-3">
                <strong>✅ Video exportado</strong>
                <a className="btn-primary ml-auto" href={output} download={(file?.name.replace(/\.[^.]+$/, "") ?? "video") + "-editado.mp4"}>Descargar MP4</a>
              </div>
              <video src={output} controls className="max-h-72 rounded" />
            </div>
          )}
        </div>

        {/* Panel lateral */}
        <aside className="flex min-h-[480px] flex-col overflow-hidden rounded-xl border border-neutral-800 bg-neutral-900 lg:max-h-[calc(100vh-90px)]">
          <nav className="grid grid-cols-5 border-b border-neutral-800 text-sm">
            {([["ia", "✨ IA"], ["clips", "Clips"], ["texto", "Texto"], ["subs", "Subtítulos"], ["estilo", "Estilo"]] as [Tab, string][]).map(([k, l]) => (
              <button key={k} onClick={() => setTab(k)} className={`py-2.5 ${tab === k ? "bg-yellow-400 font-bold text-black" : "hover:bg-neutral-800"}`}>{l}</button>
            ))}
          </nav>

          {busy && <div className="animate-pulse border-b border-neutral-800 bg-yellow-400/10 px-3 py-2 text-sm text-yellow-300">{busy}</div>}

          {tab === "ia" && (
            <div className="flex min-h-0 flex-1 flex-col">
              <div className="flex-1 space-y-2 overflow-y-auto p-3">
                {msgs.map((m, i) => (
                  <div key={i} className={`max-w-[90%] whitespace-pre-wrap rounded-lg px-3 py-2 text-sm ${m.role === "user" ? "ml-auto bg-yellow-400 text-black" : "bg-neutral-800"} break-words`}><Linkify text={m.text} /></div>
                ))}
                <div ref={chatEnd} />
              </div>
              <div className="flex flex-wrap gap-1.5 px-3 pb-2">
                {SUGGESTIONS.map((s) => (
                  <button key={s} className="rounded-full border border-neutral-700 px-2.5 py-1 text-xs hover:border-yellow-400 hover:text-yellow-300" onClick={() => ask(s)} disabled={!!busy}>{s}</button>
                ))}
              </div>
              <form className="flex gap-2 border-t border-neutral-800 p-3" onSubmit={(e) => { e.preventDefault(); void ask(input); }}>
                <input className="input flex-1" value={input} onChange={(e) => setInput(e.target.value)} placeholder="Ej: cortá del segundo 5 al 12" />
                <button className="btn-primary" disabled={!!busy || !input.trim()}>Enviar</button>
              </form>
            </div>
          )}

          {tab === "clips" && project && (
            <div className="flex min-h-0 flex-1 flex-col gap-3 p-3 text-sm">
              <p className="text-neutral-400">
                Pedile a la IA «hacé 3 clips de los mejores momentos» o generá clips automáticos según la actividad del audio.
              </p>
              <div className="flex gap-2">
                <button className="btn-ghost flex-1" disabled={!!busy} onClick={() => autoClips(3)}>⚡ Clips automáticos</button>
                <button
                  className="btn-ghost"
                  onClick={() => {
                    const t = videoRef.current?.currentTime ?? 0;
                    commit({ ...project, clips: [...project.clips, { id: uid(), start: t, end: Math.min(project.duration, t + 15), title: `Clip ${project.clips.length + 1}` }] });
                  }}
                >
                  + En cursor
                </button>
              </div>
              <div className="flex-1 space-y-2 overflow-y-auto">
                {project.clips.map((c) => {
                  const upd = (patch: Partial<typeof c>) => commit({ ...project, clips: project.clips.map((x) => (x.id === c.id ? { ...x, ...patch } : x)) });
                  return (
                    <div key={c.id} className="space-y-1 rounded border border-emerald-700/60 p-2">
                      <input className="input w-full" value={c.title} onChange={(e) => upd({ title: e.target.value })} />
                      <div className="flex items-center gap-1 text-xs">
                        <input className="input w-16 py-1" type="number" step={0.5} value={+c.start.toFixed(1)} onChange={(e) => upd({ start: +e.target.value })} />
                        →
                        <input className="input w-16 py-1" type="number" step={0.5} value={+c.end.toFixed(1)} onChange={(e) => upd({ end: +e.target.value })} />
                        <span className="text-neutral-500">{(c.end - c.start).toFixed(1)} s</span>
                        <button
                          className="ml-auto text-emerald-400"
                          onClick={() => {
                            if (!videoRef.current) return;
                            videoRef.current.currentTime = c.start;
                            void videoRef.current.play();
                          }}
                        >
                          ▶ Ver
                        </button>
                        <button className="text-red-400" onClick={() => commit({ ...project, clips: project.clips.filter((x) => x.id !== c.id) })}>Borrar</button>
                      </div>
                    </div>
                  );
                })}
                {!project.clips.length && <p className="text-neutral-500">Todavía no hay clips.</p>}
              </div>
              <button className="btn-primary" disabled={!project.clips.length || !!exporting} onClick={exportClips}>
                Exportar {project.clips.length || ""} clips
              </button>
              {clipOutputs.map((o) => (
                <a key={o.url} className="btn-ghost text-center" href={o.url} download={`${o.title}.mp4`}>⬇ {o.title}.mp4</a>
              ))}
            </div>
          )}

          {tab === "texto" && project && <TextPanel project={project} time={time} commit={commit} />}

          {tab === "subs" && project && (
            <div className="flex min-h-0 flex-1 flex-col gap-3 p-3 text-sm">
              <div className="flex gap-2">
                <select className="input w-auto" value={lang} onChange={(e) => setLang(e.target.value)}>
                  <option value="spanish">Español</option>
                  <option value="english">Inglés</option>
                  <option value="portuguese">Portugués</option>
                  <option value="auto">Detectar</option>
                </select>
                <button className="btn-primary flex-1" onClick={runTranscribe} disabled={!!busy}>
                  {project.captions.length ? "Volver a transcribir" : "Generar subtítulos con IA"}
                </button>
              </div>
              <p className="text-xs text-neutral-500">Whisper corre en tu navegador: el audio no sale de tu computadora.</p>
              {project.captions.length > 0 && (
                <label className="flex items-center gap-2">
                  <input type="checkbox" checked={project.captionsEnabled} onChange={(e) => commit({ ...project, captionsEnabled: e.target.checked })} />
                  Mostrar subtítulos en el video
                </label>
              )}
              <div className="flex-1 space-y-1 overflow-y-auto">
                {project.captions.map((c, i) => (
                  <div key={i} className={`flex items-center gap-2 rounded p-1 ${time >= c.start && time < c.end ? "bg-yellow-400/15" : ""}`}>
                    <button className="font-mono text-xs text-yellow-400" onClick={() => videoRef.current && (videoRef.current.currentTime = c.start)}>{fmt(c.start)}</button>
                    <input
                      className="input flex-1 py-1"
                      value={c.text}
                      onChange={(e) => setProject({ ...project, captions: project.captions.map((x, j) => (j === i ? { ...x, text: e.target.value } : x)) })}
                    />
                  </div>
                ))}
              </div>
            </div>
          )}

          {tab === "estilo" && project && (
            <div className="space-y-5 p-3 text-sm">
              <div>
                <h3 className="mb-2 font-bold">Formato</h3>
                <div className="grid grid-cols-4 gap-2">
                  {ASPECTS.map((a) => (
                    <button key={a} className={project.aspect === a ? "btn-primary" : "btn-ghost"} onClick={() => commit({ ...project, aspect: a })}>{a === "original" ? "Original" : a}</button>
                  ))}
                </div>
              </div>
              <div>
                <h3 className="mb-2 font-bold">Filtro</h3>
                <div className="grid grid-cols-3 gap-2">
                  {(Object.keys(FILTERS) as FilterPreset[]).map((f) => (
                    <button key={f} className={project.filter === f ? "btn-primary" : "btn-ghost"} onClick={() => commit({ ...project, filter: f })}>{FILTERS[f].label}</button>
                  ))}
                </div>
              </div>
              <div>
                <h3 className="mb-2 font-bold">Silencios</h3>
                <button className="btn-ghost w-full" disabled={!!busy} onClick={async () => commit(await removeSilences(project))}>Quitar silencios automáticamente</button>
              </div>
              <button className="btn-ghost w-full" onClick={() => commit(newProject(project.duration))}>Restaurar video original</button>
            </div>
          )}
        </aside>
      </div>
    </div>
  );
}

function posClass(p: TextPosition) {
  return p === "top" ? "top-[8%]" : p === "center" ? "top-1/2 -translate-y-1/2" : "bottom-[12%]";
}

function TextPanel({ project, time, commit }: { project: Project; time: number; commit: (p: Project) => void }) {
  const [text, setText] = useState("");
  const [len, setLen] = useState(3);
  const [pos, setPos] = useState<TextPosition>("top");
  const update = (id: string, patch: Partial<Project["overlays"][number]>) =>
    commit({ ...project, overlays: project.overlays.map((o) => (o.id === id ? { ...o, ...patch } : o)) });
  return (
    <div className="flex min-h-0 flex-1 flex-col gap-3 p-3 text-sm">
      <form
        className="space-y-2"
        onSubmit={(e) => {
          e.preventDefault();
          if (!text.trim()) return;
          commit({ ...project, overlays: [...project.overlays, { id: uid(), text, start: time, end: Math.min(project.duration, time + len), position: pos }] });
          setText("");
        }}
      >
        <textarea className="input h-16 w-full" value={text} onChange={(e) => setText(e.target.value)} placeholder="Texto a mostrar" />
        <div className="flex gap-2">
          <select className="input" value={pos} onChange={(e) => setPos(e.target.value as TextPosition)}>
            <option value="top">Arriba</option><option value="center">Centro</option><option value="bottom">Abajo</option>
          </select>
          <input className="input w-20" type="number" min={0.5} step={0.5} value={len} onChange={(e) => setLen(+e.target.value)} title="Duración (s)" />
          <button className="btn-primary flex-1">Agregar en {fmt(time)}</button>
        </div>
      </form>
      <div className="flex-1 space-y-2 overflow-y-auto">
        {project.overlays.map((o) => (
          <div key={o.id} className="space-y-1 rounded border border-neutral-800 p-2">
            <input className="input w-full" value={o.text} onChange={(e) => update(o.id, { text: e.target.value })} />
            <div className="flex items-center gap-1 text-xs">
              <input className="input w-16 py-1" type="number" step={0.1} value={+o.start.toFixed(1)} onChange={(e) => update(o.id, { start: +e.target.value })} />
              →
              <input className="input w-16 py-1" type="number" step={0.1} value={+o.end.toFixed(1)} onChange={(e) => update(o.id, { end: +e.target.value })} />
              <select className="input py-1" value={o.position} onChange={(e) => update(o.id, { position: e.target.value as TextPosition })}>
                <option value="top">Arriba</option><option value="center">Centro</option><option value="bottom">Abajo</option>
              </select>
              <button className="ml-auto text-red-400" onClick={() => commit({ ...project, overlays: project.overlays.filter((x) => x.id !== o.id) })}>Borrar</button>
            </div>
          </div>
        ))}
        {!project.overlays.length && <p className="text-neutral-500">Todavía no hay textos.</p>}
      </div>
    </div>
  );
}

function UploadScreen({ onFile }: { onFile: (f: File) => void }) {
  const [over, setOver] = useState(false);
  return (
    <main className="flex min-h-screen flex-col items-center justify-center gap-8 bg-neutral-950 p-6 text-neutral-100">
      <div className="text-center">
        <h1 className="text-4xl font-black tracking-tight sm:text-6xl">
          Editá videos <span className="text-yellow-400">hablándole a la IA</span>
        </h1>
        <p className="mx-auto mt-4 max-w-xl text-neutral-400">
          Cortes, resúmenes, subtítulos automáticos, quitar silencios, textos, filtros y formato vertical. Todo se procesa en tu navegador.
        </p>
      </div>
      <label
        onDragOver={(e) => { e.preventDefault(); setOver(true); }}
        onDragLeave={() => setOver(false)}
        onDrop={(e) => { e.preventDefault(); setOver(false); const f = e.dataTransfer.files[0]; if (f) onFile(f); }}
        className={`flex w-full max-w-xl cursor-pointer flex-col items-center gap-3 rounded-2xl border-2 border-dashed p-12 transition ${over ? "border-yellow-400 bg-yellow-400/10" : "border-neutral-700 hover:border-yellow-400"}`}
      >
        <span className="text-5xl">🎬</span>
        <span className="font-bold">Arrastrá un video o hacé click para elegirlo</span>
        <span className="text-sm text-neutral-500">MP4, MOV, WebM</span>
        <input type="file" accept="video/*" hidden onChange={(e) => e.target.files?.[0] && onFile(e.target.files[0])} />
      </label>
    </main>
  );
}

function Linkify({ text }: { text: string }) {
  const parts = text.split(/(https?:\/\/\S+)/g);
  return (
    <>
      {parts.map((part, i) =>
        /^https?:\/\//.test(part) ? (
          <a key={i} href={part} target="_blank" rel="noreferrer" className="break-all font-bold text-yellow-300 underline">
            {part.includes("credit-card") ? "Cargar tarjeta en Vercel" : part}
          </a>
        ) : (
          <span key={i}>{part}</span>
        ),
      )}
    </>
  );
}
