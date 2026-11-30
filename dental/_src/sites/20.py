# 20 · Travesía — world scroll (de la 08) para entrar + servicios como marquesinas gigantes que se abren al tocarlas
rows = "".join(f'''<div class="mrow" data-i="{i}"><button class="mr-h" aria-expanded="false"><div class="mr-track">{(f'<span>{t["s"]}</span><i>✦</i>') * 6}</div></button>
<div class="mr-b wrap"><img src="{IMG(t['img'],1200)}" alt="{t['n']}" loading="lazy"><div><span class="eyebrow">0{i+1} / 04</span><h3 class="d">{t['n']}</h3><p>{t['p']}</p><a class="btn" data-wa="Hola! Quiero consultar por {t['s'].lower()}." href="#">Consultar</a></div></div></div>''' for i, t in enumerate(TREATS))
photos = [IMG(P[k], 900) for k in ["smile_white", "clinic_a", "implant", "exam", "scan", "aligner", "smile_red", "lounge", "clinic_b", "portrait_a"]]

SITE = dict(
    n=20, name="Travesía Dental", area="Puerto Madero", logo="TRAVESÍA", concept="vuelo 3D entre fotos + servicios como marquesinas que se abren", three=True,
    fonts="family=Marcellus&family=Inter:wght@400;500;600",
    vars="--bg:#0b1016;--fg:#f0ebe2;--muted:#938d84;--line:#242b35;--acc:#cdb27e;--acc-fg:#13161b;--card:#121820;--display:'Marcellus',Georgia,serif;--dw:400;--sans:'Inter',system-ui,sans-serif",
    css="""
.hd .logo{letter-spacing:.2em;font-size:20px}
.world{height:600vh;position:relative}
.wpin{position:sticky;top:0;height:100svh;overflow:hidden}
.wpin canvas{position:absolute;inset:0;width:100%;height:100%}
.chap{position:absolute;inset:0;display:grid;place-items:center;text-align:center;opacity:0;pointer-events:none;padding:0 20px}
.chap.first{opacity:1}
.chap h1{font-size:clamp(54px,10vw,180px);line-height:.92;text-shadow:0 10px 60px rgba(0,0,0,.6)}
.chap h2{font-size:clamp(44px,8vw,140px);line-height:.95;text-shadow:0 10px 60px rgba(0,0,0,.6)}
.chap p{max-width:40ch;margin:16px auto 0;color:#d7d0c4;text-shadow:0 2px 20px rgba(0,0,0,.8)}
.chap .btn{pointer-events:auto;margin-top:26px}
@media (max-width:760px){.chap:not(.first){place-items:end center;padding-bottom:130px;background:linear-gradient(transparent 35%,rgba(11,16,22,.9) 72%)}}
/* marquesinas */
.mlist{border-top:1px solid var(--line)}
.mrow{border-bottom:1px solid var(--line)}
.mr-h{all:unset;box-sizing:border-box;display:block;width:100%;cursor:pointer;overflow:hidden;padding:clamp(10px,1.4vw,18px) 0}
.mr-h:focus-visible{outline:2px solid var(--acc);outline-offset:-2px}
.mr-track{display:inline-flex;white-space:nowrap;animation:mq 30s linear infinite;will-change:transform}
.mrow:nth-child(even) .mr-track{animation-direction:reverse}
.mr-track span{font-family:var(--display);font-size:clamp(56px,9vw,160px);line-height:1;padding:0 .3em;transition:color .4s}
.mr-track i{font-style:normal;color:var(--acc);font-size:clamp(24px,3vw,48px);align-self:center}
.mrow:hover .mr-track span,.mrow.open .mr-track span{color:var(--acc)}
.mrow:hover .mr-track{animation-play-state:paused}
@keyframes mq{to{transform:translateX(-50%)}}
.mr-b{display:grid;grid-template-columns:1fr 1fr;gap:clamp(20px,4vw,60px);align-items:center;max-height:0;overflow:hidden;transition:max-height .8s cubic-bezier(.7,0,.2,1),padding .8s}
.mrow.open .mr-b{max-height:640px;padding-bottom:40px}
.mr-b img{width:100%;aspect-ratio:16/10;object-fit:cover;border-radius:18px}
.mr-b h3{font-size:clamp(34px,4vw,64px);margin:10px 0 12px}
.mr-b p{color:var(--muted);margin-bottom:20px;max-width:44ch}
@media (max-width:760px){.mr-b{grid-template-columns:1fr}}
.after{position:relative;background:var(--bg)}
""",
    hero=f"""<section class="world" id="world"><div class="wpin"><canvas id="gl" aria-label="Recorrido 3D"></canvas>
  <div class="chap first"><div><p class="eyebrow">Clínica dental · Puerto Madero</p><h1 class="d" data-split data-split-now>Un viaje hacia tu sonrisa.</h1><a class="btn" data-wa href="#">Agendar evaluación</a></div></div>
  <div class="chap"><div><p class="eyebrow">Capítulo I</p><h2 class="d">Te escuchamos.</h2><p>Una conversación sin apuro sobre lo que querés lograr.</p></div></div>
  <div class="chap"><div><p class="eyebrow">Capítulo II</p><h2 class="d">Te escaneamos.</h2><p>Fotos y escaneo 3D, sin pastas. Tu boca en la pantalla.</p></div></div>
  <div class="chap"><div><p class="eyebrow">Capítulo III</p><h2 class="d">Lo diseñamos.</h2><p>Simulación de tu sonrisa y presupuesto total por escrito.</p></div></div>
</div></section><div class="after">""",
    services=f"""<section class="sec" id="tratamientos"><div class="sec-h wrap"><div><p class="eyebrow">Capítulo IV · Tratamientos</p><h2 class="d" data-split>Elegí tu destino.</h2></div><p>Tocá una línea para abrirla.</p></div><div class="mlist">{rows}</div></section>""",
    intro="El recorrido completo, <em>en concreto</em>: diagnóstico, diseño, presupuesto y tratamiento.",
    docs=[("Dra. Lorena Aguirre", "Implantología", "doc_w2"), ("Dr. Gonzalo Peña", "Ortodoncia y estética", "doc_m")],
    cta="Empezá el <em>viaje</em>.", address="Juana Manso 0000, Puerto Madero",
    js="""
document.querySelectorAll(".mrow").forEach((r) => { const b = r.querySelector(".mr-h"); b.addEventListener("click", () => {
  const o = !r.classList.contains("open"); document.querySelectorAll(".mrow").forEach((x) => { x.classList.remove("open"); x.querySelector(".mr-h").setAttribute("aria-expanded", "false"); });
  if (o) { r.classList.add("open"); b.setAttribute("aria-expanded", "true"); } setTimeout(() => ScrollTrigger.refresh(), 850); }); });
""",
    module="""
import { corridor } from "../_kit/fx/three-fx.js";
const fx = corridor(document.getElementById("gl"), """ + str(photos).replace("'", '"') + """, { bg: 0x0b1016, line: 0xcdb27e, len: 80, rings: 3 });
const chaps = [...document.querySelectorAll(".chap")];
ScrollTrigger.create({ trigger: "#world", start: "top top", end: "bottom bottom", onUpdate: (s) => fx.set(s.progress) });
(function lp() { const k = fx.progress * 4; chaps.forEach((c, i) => { const d = Math.abs(k - i - .35); const o = i === 0 ? Math.max(0, 1 - k * 2.2) : Math.max(0, 1 - Math.max(0, d - .2) * 3.2); c.style.opacity = o.toFixed(3); c.style.visibility = o < .02 ? "hidden" : "visible"; }); requestAnimationFrame(lp); })();
""",
)
