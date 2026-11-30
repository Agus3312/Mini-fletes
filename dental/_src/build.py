"""Generador de webs dentales.
Cada web = tema (colores, fuentes) + inicio + servicios (piezas con idea propia) + secciones comunes.
Uso: python3 dental/_src/build.py            -> genera dental/11..20/index.html
Los sitios se definen en dental/_src/sites/NN.py con un dict SITE.
"""
import html, pathlib, runpy

ROOT = pathlib.Path(__file__).resolve().parents[1]
IMG = lambda i, w=1400: f"https://images.unsplash.com/photo-{i}?auto=format&fit=crop&w={w}&q=75"

# Fotos verificadas (Unsplash, licencia libre)
P = dict(
    smile_red="1494790108377-be9c29b29330", smile_white="1580489944761-15a19d654956", portrait_a="1544005313-94ddf0286df2",
    portrait_b="1534528741775-53994a69daeb", portrait_c="1438761681033-6461ffad8d80", man_smile="1507003211169-0a1dd7228f2d",
    implant="1593022356769-11f762e25ed9", aligner="1609840114035-3c981b782dfe", scan="1600170311833-c2cf5280ce49",
    exam="1606811971618-4486d14f3f99", dentist_mask="1606265752439-1f18756aa5fc", xray="1588776814546-1ffcf47267a5",
    clinic_a="1629909613654-28e377c37b09", clinic_b="1629909615184-74f495363b67", clinic_c="1609207825181-52d3214556dd",
    chair="1598256989800-fe5f95da9787", lounge="1618221195710-dd6b41faaea6", brushes="1607613009820-a29f7bb81c04",
    doc_w="1559839734-2b71ea197ec2", doc_m="1612349317150-e413f6a5b16d", doc_w2="1631217868264-e5b90bb7e133",
    doc_m2="1622253692010-333f2da6031d", doc_m3="1551601651-2a8555f1a136",
)

TREATS = [
    dict(k="implantes", n="Implantes dentales", s="Implantes", p="Reemplazamos piezas perdidas con implantes planificados sobre tomografía 3D, con cirugía guiada y, cuando el caso lo permite, carga inmediata.", chips=["Cirugía guiada", "Tomografía 3D", "Carga inmediata*"], img=P["implant"]),
    dict(k="alineadores", n="Alineadores invisibles", s="Alineadores", p="Ortodoncia transparente y removible. Antes de empezar ves la simulación de cada etapa y del resultado estimado.", chips=["Simulación digital", "Removibles", "Controles periódicos"], img=P["aligner"]),
    dict(k="estetica", n="Estética dental", s="Estética", p="Carillas, blanqueamiento y contorneado diseñados en armonía con tu rostro, con prueba previa del diseño.", chips=["Diseño de sonrisa", "Carillas", "Blanqueamiento"], img=P["smile_white"]),
    dict(k="rehabilitacion", n="Rehabilitación oral", s="Rehabilitación", p="Planes integrales para recuperar función y estética en etapas claras, con prótesis fijas sobre implantes.", chips=["Prótesis sobre implantes", "Plan por etapas"], img=P["scan"]),
]

STEPS = [("Evaluación", "Fotos, escaneo intraoral 3D y diagnóstico en una sola visita."),
         ("Diseño", "Simulación del resultado estimado y plan de etapas."),
         ("Presupuesto", "Costo total por escrito, con cuotas y opciones."),
         ("Tratamiento", "Sesiones programadas y controles incluidos.")]

VOICES = [("Me mostraron en pantalla cómo iba a quedar antes de empezar. Eso me dio tranquilidad.", "Lucía M.", "Alineadores"),
          ("El presupuesto del primer día fue exactamente lo que pagué. Cero sorpresas.", "Federico R.", "Implante unitario"),
          ("Llegué con miedo y me atendieron con una paciencia enorme.", "Carmen T.", "Rehabilitación"),
          ("Quería algo natural y es exactamente lo que logramos.", "Josefina A.", "Carillas")]

FAQ = [("¿Duele colocarse un implante?", "Se realiza con anestesia local. La mayoría de los pacientes lo describe como menos molesto que una extracción, y te damos indicaciones claras para los días posteriores."),
       ("¿Cuánto dura un tratamiento con alineadores?", "Entre 6 y 18 meses según el caso. En la evaluación te mostramos la simulación con el tiempo estimado."),
       ("¿Qué es la carga inmediata?", "*Colocar una corona provisoria el mismo día del implante. Solo es posible cuando el hueso y el caso lo permiten; lo evaluamos con tomografía."),
       ("¿Trabajan con obras sociales o prepagas?", "Atendemos de forma particular y emitimos la documentación para que puedas pedir reintegro según tu cobertura."),
       ("¿Se puede financiar?", "Sí, con cuotas con tarjeta y planes por etapas, detallados en el presupuesto escrito.")]

e = html.escape


def head(S):
    im = '<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.min.js"}}</script>' if S.get("three") else ""
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(S['name'])} · {e(S['area'])}</title>
<meta name="description" content="Implantes, alineadores invisibles y estética dental en {e(S['area'])}. Planificación digital y presupuesto por escrito.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?{S['fonts']}&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../_kit/kit.css"><link rel="stylesheet" href="../_kit/sections.css">
<style>
/* {S['n']} · {S['name']} — {S['concept']} */
:root{{{S['vars']}}}
{S.get('css','')}
</style>
{im}
</head>
<body class="{S.get('body','')}">"""


def header(S):
    return f"""<header class="hd wrap"><a class="logo" href="#">{S['logo']}</a><nav><a href="#tratamientos">Tratamientos</a><a href="#proceso">Proceso</a><a href="#equipo">Equipo</a><a href="#preguntas">Preguntas</a><a class="btn" data-wa href="#">Turnos</a></nav></header>"""


def intro(S):
    a, b, c = S.get("stats", (("12", "años"), ("1800", "pacientes"), ("4.9", "en Google")))
    return f"""<section class="sec wrap"><div class="intro">
  <div><p class="eyebrow">La clínica</p><p class="big" data-split style="margin-top:16px">{S['intro']}</p></div>
  <div class="stats" data-reveal="up"><div><strong data-count="{a[0]}">{a[0]}</strong><span>{a[1]}</span></div><div><strong data-count="{b[0]}">{b[0]}</strong><span>{b[1]}</span></div><div><strong data-count="{c[0]}">{c[0]}</strong><span>{c[1]}</span></div></div>
</div></section>"""


def process(S):
    li = "".join(f'<li data-n="{i+1}"><b>{t}</b><p>{d}</p></li>' for i, (t, d) in enumerate(STEPS))
    return f"""<section class="sec wrap" id="proceso"><div class="sec-h"><div><p class="eyebrow">Proceso</p><h2 class="d" data-split>{S.get('proc_title','Cuatro pasos, sin sorpresas.')}</h2></div><p>Desde la primera consulta sabés qué vamos a hacer, cuánto tarda y cuánto cuesta.</p></div>
<ol class="steps" role="list"><span class="fill"></span>{li}</ol></section>"""


def team(S):
    (n1, r1, i1), (n2, r2, i2) = S["docs"]
    return f"""<section class="sec wrap" id="equipo"><div class="sec-h"><div><p class="eyebrow">Equipo</p><h2 class="d" data-split>Quiénes te atienden.</h2></div></div>
<div class="team"><article class="doc"><figure class="ph" data-reveal="clip"><img src="{IMG(P[i1],1000)}" alt="{n1}" loading="lazy"></figure><h3>{n1}</h3><p>{r1} · M.N. 00000</p></article>
<article class="doc"><figure class="ph" data-reveal="clip"><img src="{IMG(P[i2],1000)}" alt="{n2}" loading="lazy"></figure><h3>{n2}</h3><p>{r2} · M.N. 00000</p></article></div></section>"""


def voices(S):
    v = "".join(f'<article class="voice"><q>{q}</q><div class="who"><span class="stars">★★★★★</span><span>{w} · {t}</span></div></article>' for q, w, t in VOICES)
    return f"""<section class="sec wrap"><div class="sec-h"><div><p class="eyebrow">Pacientes</p><h2 class="d" data-split>Lo que nos dicen.</h2></div><p>Deslizá para leer más →</p></div><div class="voices" data-reveal="up">{v}</div></section>"""


def faq(S):
    d = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in FAQ)
    return f"""<section class="sec wrap" id="preguntas"><div class="faq"><h2 class="d" data-split>Preguntas frecuentes</h2><div>{d}</div></div></section>"""


def cta(S):
    return f"""<section class="cta wrap" id="turnos">{S.get('cta_bg','')}<p class="eyebrow">Turnos</p><h2 class="d" data-split>{S['cta']}</h2><a class="btn" data-wa href="#">Escribinos por WhatsApp →</a>
<div class="info"><p><b>Dirección</b>{S['address']}</p><p><b>Horarios</b>Lun a vie 9–20 h · Sáb 9–13 h</p><p><b>Teléfono</b>+54 9 11 0000-0000</p></div></section>
<footer class="ft wrap"><span>Director/a médico/a: {S['docs'][0][0]} · M.N. 00000</span><span>Resultados variables según cada paciente. Imágenes ilustrativas. Sitio de demostración.</span></footer>"""


def page(S):
    order = S.get("order", ["hero", "intro", "services", "process", "team", "voices", "faq", "cta"])
    parts = dict(hero=S["hero"], intro=intro(S), services=S["services"], process=process(S), team=team(S), voices=voices(S), faq=faq(S), cta=cta(S))
    parts.update(S.get("extra", {}))
    body = "\n".join(parts[k] for k in order)
    mod = f'<script type="module">\n{S["module"]}\n</script>' if S.get("module") else ""
    return f"""{head(S)}
{S.get('pre','')}
{header(S)}
<main>
{body}
</main>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/ScrollTrigger.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/lenis@1.1.13/dist/lenis.min.js"></script>
<script src="../_kit/kit.js"></script>
<script>
Kit.init({{ n: {S['n']} }});
{S.get('js','')}
</script>
{mod}
</body>
</html>
"""


if __name__ == "__main__":
    import sys
    only = set(sys.argv[1:])
    for f in sorted((ROOT / "_src" / "sites").glob("*.py")):
        if only and f.stem not in only:
            continue
        S = runpy.run_path(str(f), init_globals=dict(P=P, IMG=IMG, TREATS=TREATS, e=e))["SITE"]
        out = ROOT / f"{S['n']:02d}" / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page(S), encoding="utf-8")
        print("ok", out.relative_to(ROOT.parent))
