# 12 · Raíz — implante 3D que se arma (de la 05) con estética cálida de clínica + lista de servicios que se invierte (de la 09)
rows = "".join(f'''<a class="irow" href="#turnos" data-wa="Hola! Quiero consultar por {t['s'].lower()}."><span class="ir-n">0{i+1}</span><h3>{t['n']}</h3><p>{t['p']}</p><img src="{IMG(t['img'],500)}" alt="" loading="lazy"></a>''' for i, t in enumerate(TREATS))

SITE = dict(
    n=12, name="Raíz Implantes", area="Caballito", logo="Raíz<span style='color:var(--acc)'>.</span>", concept="implante 3D cálido que se arma con el scroll + lista que se invierte", three=True,
    fonts="family=Fraunces:ital,opsz,wght@0,9..144,400;0,9..144,500;1,9..144,400&family=Manrope:wght@400;500;600",
    vars="--bg:#f3efe8;--fg:#1f2523;--muted:#6c6f6a;--line:#ddd5c8;--acc:#1f6b67;--acc-fg:#fff;--card:#fbf8f3;--display:'Fraunces',Georgia,serif;--dw:500;--sans:'Manrope',system-ui,sans-serif",
    css="""
.asm{height:430vh;position:relative}
.asm-pin{position:sticky;top:0;height:100svh;overflow:hidden}
.asm canvas{position:absolute;inset:0;width:100%;height:100%}
.asm .glow{position:absolute;right:-10vw;top:10vh;width:70vw;height:70vw;border-radius:50%;background:radial-gradient(circle,#fff8ec 0,rgba(243,239,232,0) 60%);pointer-events:none}
.asm-copy{position:absolute;inset:0;display:flex;align-items:center;pointer-events:none}
.st{position:absolute;max-width:min(520px,46vw);opacity:0;transform:translateY(24px);transition:opacity .7s,transform .7s}
.st.on{opacity:1;transform:none}
.st h1{font-size:clamp(54px,7.4vw,124px);line-height:.92;margin:14px 0 20px}
.st h2{font-size:clamp(40px,5vw,80px);line-height:.95;margin:12px 0 16px}
.st h1 em,.st h2 em{color:var(--acc)}
.st p{color:var(--muted);max-width:40ch}
.st .row{display:flex;gap:12px;flex-wrap:wrap;margin-top:26px;pointer-events:auto}
.st .tag{display:inline-flex;gap:8px;font-size:13px;border:1px solid var(--line);border-radius:999px;padding:6px 14px;background:var(--card);margin:16px 6px 0 0}
.meter{position:absolute;left:max(18px,4vw);right:max(18px,4vw);bottom:28px;display:grid;grid-template-columns:repeat(3,1fr);gap:10px;font-size:12px;color:var(--muted)}
.meter div{border-top:2px solid var(--line);padding-top:8px;transition:border-color .4s,color .4s}
.meter div.on{border-color:var(--acc);color:var(--fg)}
@media (max-width:760px){.asm-copy{align-items:flex-end;padding-bottom:84px}.st{max-width:none;left:16px;right:16px;background:rgba(251,248,243,.86);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);padding:20px;border-radius:20px;border:1px solid var(--line)}.st h1{font-size:46px}.st h2{font-size:38px}.meter{display:none}}
/* lista que se invierte */
.ilist{border-top:1px solid var(--fg)}
.irow{display:grid;grid-template-columns:70px 1fr 1fr 120px;gap:24px;align-items:center;padding:clamp(18px,2.4vw,30px) 0;border-bottom:1px solid var(--fg);text-decoration:none;position:relative;isolation:isolate}
.irow::before{content:"";position:absolute;inset:0 calc(-1*max(18px,4vw));background:var(--acc);transform:scaleY(0);transform-origin:bottom;transition:transform .5s cubic-bezier(.7,0,.2,1);z-index:-1}
.irow:hover::before{transform:scaleY(1);transform-origin:top}
.irow:hover{color:#fff}.irow:hover p{color:#d8ece9}
.ir-n{font-family:var(--display);font-style:italic;font-size:24px;color:var(--acc);transition:color .3s}
.irow:hover .ir-n{color:#fff}
.irow h3{font-family:var(--display);font-weight:400;font-size:clamp(34px,4.4vw,72px);line-height:.95;transition:transform .5s cubic-bezier(.2,.8,.2,1)}
.irow:hover h3{transform:translateX(12px)}
.irow p{color:var(--muted);font-size:15px;max-width:42ch;transition:color .3s}
.irow img{width:120px;height:120px;object-fit:cover;border-radius:16px;transform:rotate(4deg) scale(.9);opacity:.85;transition:transform .5s,opacity .5s}
.irow:hover img{transform:rotate(-3deg) scale(1.08);opacity:1}
@media (max-width:760px){.irow{grid-template-columns:1fr auto;gap:8px}.irow p{grid-column:1/-1}.irow img{width:72px;height:72px;grid-row:1/3;grid-column:2}.ir-n{display:none}}
""",
    hero="""<section class="asm" id="asm"><div class="asm-pin">
  <span class="glow"></span><canvas id="gl" aria-label="Implante dental en 3D"></canvas>
  <div class="asm-copy wrap">
    <div class="st on" data-s="0"><p class="eyebrow">Implantes dentales · Caballito</p><h1 class="d" data-split data-split-now>Volver a <em>morder</em> con confianza.</h1><p>Scrolleá y mirá cómo se arma un implante, pieza por pieza.</p><div class="row"><a class="btn" data-wa href="#">Agendar evaluación</a><a class="btn ghost" href="#tratamientos">Tratamientos</a></div></div>
    <div class="st" data-s="1"><p class="eyebrow">01 · El implante</p><h2 class="d">Una raíz <em>nueva</em>.</h2><p>Un tornillo de titanio biocompatible que se integra al hueso y reemplaza la raíz perdida.</p><span class="tag">Titanio grado 4</span><span class="tag">Cirugía guiada</span></div>
    <div class="st" data-s="2"><p class="eyebrow">02 · El pilar</p><h2 class="d">El <em>conector</em>.</h2><p>Une el implante con la corona y da forma natural a la encía.</p><span class="tag">Hecho a medida</span></div>
    <div class="st" data-s="3"><p class="eyebrow">03 · La corona</p><h2 class="d">Tu diente, <em>de vuelta</em>.</h2><p>Diseñada en 3D con el color y la forma de tus dientes vecinos.</p><span class="tag">Zirconio / porcelana</span><span class="tag">Diseño digital</span></div>
  </div>
  <div class="meter" id="meter"><div>01 · Implante</div><div>02 · Pilar</div><div>03 · Corona</div></div>
</div></section>""",
    services=f"""<section class="sec wrap" id="tratamientos"><div class="sec-h"><div><p class="eyebrow">Tratamientos</p><h2 class="d" data-split>Además de implantes.</h2></div><p>Pasá el mouse o tocá cada uno para consultar.</p></div><div class="ilist">{rows}</div></section>""",
    intro="Hacemos <em>implantes</em> todos los días. Por eso planificamos cada uno sobre tomografía, con tiempos y costos claros desde el primer día.",
    stats=(("15", "años"), ("2600", "implantes colocados"), ("4.9", "en Google")),
    docs=[("Dr. Ezequiel Mora", "Implantología", "doc_m2"), ("Dra. Paula Iturbe", "Prótesis y rehabilitación", "doc_w2")],
    cta="Volvé a <em>sonreír</em> completo.", address="Av. Rivadavia 0000, Caballito",
    module="""
import { implant } from "../_kit/fx/three-fx.js";
const fx = implant(document.getElementById("gl"), { metal: 0xd9ccb2, rim: 0xffe0b2, gum: 0xe9b0a6, x: 2.3, mScale: .6, mY: 1.25 });
const steps = [...document.querySelectorAll(".st")], meter = [...document.querySelectorAll("#meter div")];
ScrollTrigger.create({ trigger: "#asm", start: "top top", end: "bottom bottom", scrub: true, onUpdate: (s) => {
  fx.set(s.progress); const k = Math.min(3, Math.floor(s.progress * 4.1));
  steps.forEach((el, i) => el.classList.toggle("on", i === k)); meter.forEach((m, i) => m.classList.toggle("on", i < k));
} });
""",
)
