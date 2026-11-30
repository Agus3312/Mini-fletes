# 16 · Órbita — partículas (de la 10), pero los SERVICIOS manejan la forma: cada tratamiento convierte la nube en diente, implante, alineador o sonrisa
tabs = "".join(f'''<button class="otab{' on' if i == 0 else ''}" data-shape="{[2, 3, 4, 1][i]}" aria-pressed="{'true' if i == 0 else 'false'}"><span>0{i+1}</span>{t['s']}</button>''' for i, t in enumerate(TREATS))
panels = "".join(f'''<div class="opanel{' on' if i == 0 else ''}"><h3 class="d">{t['n']}</h3><p>{t['p']}</p><ul>{''.join(f'<li>{c}</li>' for c in t['chips'])}</ul><a class="btn" data-wa="Hola! Quiero consultar por {t['s'].lower()}." href="#">Consultar</a></div>''' for i, t in enumerate(TREATS))

SITE = dict(
    n=16, name="Órbita Dental", area="Olivos", logo="órbita", concept="partículas que toman la forma de cada tratamiento", three=True,
    fonts="family=Fraunces:ital,opsz,wght@0,9..144,300;0,9..144,400;1,9..144,300&family=Plus+Jakarta+Sans:wght@400;500;600",
    vars="--bg:#08111b;--fg:#e8eef5;--muted:#8b98a9;--line:#1c2a3b;--acc:#5fd3c6;--acc-fg:#062019;--card:#0e1a28;--display:'Fraunces',Georgia,serif;--dw:300;--sans:'Plus Jakarta Sans',system-ui,sans-serif",
    css="""
#gl{position:fixed;inset:0;width:100%;height:100%;z-index:0}
main,.ft{position:relative;z-index:1}
.hd .logo{font-style:italic}
.hero{min-height:100svh;display:flex;align-items:center}
.hero .in{max-width:560px}
.hero h1{font-size:clamp(56px,9vw,160px);line-height:.9;margin:16px 0 22px}
.hero h1 em{color:var(--acc)}
.hero p{color:var(--muted);max-width:38ch;margin-bottom:28px}
@media (max-width:760px){.hero{align-items:flex-end;padding-bottom:110px}}
.solid{background:linear-gradient(rgba(8,17,27,0),var(--bg) 160px)}
/* servicios que manejan las partículas */
.orb{min-height:100svh;display:grid;grid-template-columns:1fr 1fr;align-items:center;gap:30px}
.orb-ui{max-width:540px}
.orb h2{font-size:clamp(44px,6vw,100px);margin:12px 0 26px}
.otabs{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:26px}
.otab{all:unset;cursor:pointer;display:inline-flex;gap:10px;align-items:center;padding:11px 18px;border-radius:999px;border:1px solid var(--line);font-weight:500;font-size:15px;transition:background .3s,color .3s,border-color .3s}
.otab span{font-size:11px;opacity:.6}
.otab:hover{border-color:var(--acc)}
.otab.on{background:var(--acc);color:var(--acc-fg);border-color:var(--acc)}
.otab:focus-visible{outline:2px solid var(--acc);outline-offset:3px}
.opanels{display:grid}
.opanel{grid-area:1/1;opacity:0;transform:translateY(16px);transition:opacity .5s,transform .6s;pointer-events:none;background:rgba(14,26,40,.7);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);border:1px solid var(--line);border-radius:22px;padding:26px}
.opanel.on{opacity:1;transform:none;pointer-events:auto}
.opanel h3{font-size:clamp(30px,3vw,46px);margin-bottom:10px}
.opanel p{color:var(--muted)}
.opanel ul{list-style:none;padding:0;margin:16px 0 20px;display:flex;flex-wrap:wrap;gap:8px}
.opanel li{font-size:13px;border:1px solid var(--line);border-radius:999px;padding:5px 12px}
@media (max-width:820px){.orb{grid-template-columns:1fr;align-items:end;padding-bottom:90px;min-height:110svh}}
""",
    pre='<canvas id="gl" aria-hidden="true"></canvas>',
    hero="""<section class="hero wrap"><div class="in"><p class="eyebrow" data-reveal="fade">Clínica dental · Olivos</p><h1 class="d" data-split data-split-now>Cada detalle <em>cuenta</em>.</h1><p data-reveal="up">Implantes, alineadores y estética dental planificados con precisión digital.</p><div data-reveal="up" style="display:flex;gap:12px;flex-wrap:wrap"><a class="btn" data-wa href="#">Agendar evaluación</a><a class="btn ghost" href="#tratamientos">Elegí un tratamiento</a></div></div></section>""",
    services=f"""<section class="orb wrap" id="tratamientos"><div class="orb-ui"><p class="eyebrow">Tratamientos</p><h2 class="d" data-split>Elegí y mirá cómo toma forma.</h2>
<div class="otabs" role="group" aria-label="Tratamientos">{tabs}</div><div class="opanels">{panels}</div></div></section><div class="solid">""",
    order=["hero", "services", "intro", "process", "team", "voices", "faq", "cta"],
    intro="Tu boca en <em>miles de puntos</em>: el escaneo intraoral registra cada pieza en 3D, sin pastas ni moldes.",
    docs=[("Dra. Florencia Vidal", "Implantología", "doc_w"), ("Dr. Andrés Cano", "Ortodoncia", "doc_m")],
    cta="Unamos los <em>puntos</em>.", address="Av. Maipú 0000, Olivos",
    module="""
import { particles } from "../_kit/fx/three-fx.js";
const fx = particles(document.getElementById("gl"), { c1: 0x5fd3c6, c2: 0xf3f7ff, x: 2.4 });
setTimeout(() => fx.shape(1), 600);
const tabs = [...document.querySelectorAll(".otab")], panels = [...document.querySelectorAll(".opanel")];
let picked = 0;
const pick = (i) => { picked = i; tabs.forEach((t, j) => { t.classList.toggle("on", j === i); t.setAttribute("aria-pressed", j === i); }); panels.forEach((p, j) => p.classList.toggle("on", j === i)); fx.shape(+tabs[i].dataset.shape); };
tabs.forEach((t, i) => t.addEventListener("click", () => pick(i)));
// Al entrar a servicios toma la forma elegida; al salir vuelve al diente
ScrollTrigger.create({ trigger: "#tratamientos", start: "top 60%", end: "bottom 40%", onToggle: (s) => fx.shape(s.isActive ? +tabs[picked].dataset.shape : 1) });
// Rotación automática si no se toca nada
let auto = setInterval(() => { if (ScrollTrigger.isInViewport(document.getElementById("tratamientos"), .4)) pick((picked + 1) % tabs.length); }, 4200);
tabs.forEach((t) => t.addEventListener("click", () => clearInterval(auto)));
""",
)
