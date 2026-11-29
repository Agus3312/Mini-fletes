import { generateText, Output } from "ai";
import { z } from "zod";

export const maxDuration = 60;

const MODEL = process.env.AI_MODEL ?? "anthropic/claude-sonnet-5.5";

const range = z.object({ start: z.number(), end: z.number(), title: z.string().nullable() });
const schema = z.object({
  reply: z.string().describe("Respuesta breve en español explicando lo que hiciste"),
  ops: z.array(
    z.object({
      type: z.enum([
        "cut", "keep_only", "speed", "add_text", "clear_texts", "filter",
        "remove_silences", "captions", "transcribe", "aspect", "clips", "reset",
      ]),
      start: z.number().nullable(),
      end: z.number().nullable(),
      ranges: z.array(range).nullable(),
      factor: z.number().nullable(),
      text: z.string().nullable(),
      position: z.enum(["top", "center", "bottom"]).nullable(),
      filter: z.enum(["none", "bw", "vivid", "warm", "cool", "cinematic"]).nullable(),
      aspect: z.enum(["original", "9:16", "1:1", "16:9"]).nullable(),
      enabled: z.boolean().nullable(),
      minSilence: z.number().nullable(),
    }),
  ),
});

const SYSTEM = `Sos el asistente de un editor de video. El usuario pide cambios en lenguaje natural y vos devolvés operaciones.
Todos los tiempos están en segundos del VIDEO ORIGINAL (no del resultado editado).
Operaciones (los campos que no uses van en null):
- cut {start,end}: elimina ese tramo.
- keep_only {ranges}: conserva sólo esos tramos (ideal para "hacé un resumen", "dejá las mejores partes", "recortá a 30s"). Usá la transcripción para elegir momentos con sentido completo.
- speed {start,end,factor}: cambia velocidad (0.25 a 4).
- add_text {text,start,end,position}: texto en pantalla (top|center|bottom).
- clear_texts: borra todos los textos agregados.
- filter {filter}: none|bw|vivid|warm|cool|cinematic.
- remove_silences {minSilence}: corta silencios/pausas (minSilence en s, por defecto 0.6).
- captions {enabled}: muestra u oculta subtítulos (requiere transcripción).
- transcribe: genera la transcripción automática (si no existe y el pedido la necesita: subtítulos, resumen por contenido, buscar frases).
- aspect {aspect}: original|9:16 (Reels/TikTok/Shorts)|1:1|16:9.
- clips {ranges con title}: marca clips SEPARADOS para exportar cada uno como video aparte (ej: "hacé 3 clips de los mejores momentos", "sacá shorts"). No modifica el video principal. Cada clip con sentido completo, por defecto 15-60 s, con un título corto.
- reset: vuelve al video original.
Si el usuario pide subtítulos y no hay transcripción, devolvé transcribe y luego captions enabled=true.
Si el pedido depende del contenido hablado y no hay transcripción, devolvé transcribe y pedile que repita el pedido cuando termine.
Respetá los límites de duración. No inventes contenido que no esté en la transcripción. Respuesta breve.`;

export async function POST(req: Request) {
  try {
    const { instruction, context } = await req.json();
    if (typeof instruction !== "string" || !instruction.trim()) {
      return Response.json({ error: "Falta la instrucción" }, { status: 400 });
    }
    const { output } = await generateText({
      model: MODEL,
      system: SYSTEM,
      output: Output.object({ schema }),
      prompt: `Estado actual del proyecto:\n${JSON.stringify(context).slice(0, 60000)}\n\nPedido del usuario: ${instruction}`,
    });
    return Response.json(output);
  } catch (err) {
    const msg = err instanceof Error ? err.message : String(err);
    const card = /credit card/i.test(msg);
    const auth = /api key|unauthori|401|403|oidc|AI_GATEWAY/i.test(msg);
    const error = card
      ? "La IA todavía no está activada: el dueño de la cuenta de Vercel tiene que cargar una tarjeta en https://vercel.com/d?to=%2F%5Bteam%5D%2F%7E%2Fai%3Fmodal%3Dadd-credit-card (incluye créditos gratis). Mientras tanto podés usar las herramientas manuales y «Clips automáticos» en la pestaña Clips."
      : auth
        ? "IA no configurada: falta AI_GATEWAY_API_KEY (o desplegá en Vercel con AI Gateway)."
        : msg;
    return Response.json({ error }, { status: card || auth ? 503 : 500 });
  }
}
