export type Segment = { id: string; start: number; end: number; speed: number };

export type TextPosition = "top" | "center" | "bottom";

export type Overlay = {
  id: string;
  text: string;
  start: number; // tiempo del video original (s)
  end: number;
  position: TextPosition;
};

export type Caption = { start: number; end: number; text: string };

export type Clip = { id: string; start: number; end: number; title: string };

export type FilterPreset = "none" | "bw" | "vivid" | "warm" | "cool" | "cinematic";
export type Aspect = "original" | "9:16" | "1:1" | "16:9";

export type Project = {
  duration: number;
  segments: Segment[];
  overlays: Overlay[];
  captions: Caption[];
  captionsEnabled: boolean;
  clips: Clip[];
  filter: FilterPreset;
  aspect: Aspect;
};

// Operaciones que puede devolver la IA (formato plano para salida estructurada)
export type AiOp = {
  type:
    | "cut"
    | "keep_only"
    | "speed"
    | "add_text"
    | "clear_texts"
    | "filter"
    | "remove_silences"
    | "captions"
    | "transcribe"
    | "aspect"
    | "clips"
    | "reset";
  start: number | null;
  end: number | null;
  ranges: { start: number; end: number; title?: string | null }[] | null;
  factor: number | null;
  text: string | null;
  position: TextPosition | null;
  filter: FilterPreset | null;
  aspect: Aspect | null;
  enabled: boolean | null;
  minSilence: number | null;
};

export type AiResponse = { reply: string; ops: AiOp[] };
