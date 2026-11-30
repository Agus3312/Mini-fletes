# 14 · Perla — perla líquida 3D (de la 07) + lista que se invierte con foto que sigue al cursor (de la 09 y la 01)
rows = "".join(f'''<div class="prow" data-img="{i}"><button class="pr-h" aria-expanded="false"><span class="pr-n">0{i+1}</span><span class="pr-t">{t['n']}</span><span class="pr-x">+</span></button>
<div class="pr-b"><img src="{IMG(t['img'],900)}" alt="{t['n']}" loading="lazy"><div><p>{t['p']}</p><ul>{''.join(f'<li>{c}</li>' for c in t['chips'])}</ul><a class="btn" data-wa="Hola! Quiero consultar por {t['s'].lower()}." href="#">Consultar</a></div></div></div>''' for i, t in enumerate(TREATS))

SITE = dict(
    n=14, name="Perla Odontología", area="Nordelta", logo="Perla", concept="perla líquida 3D + lista que se invierte con foto que sigue al cursor", three=True,
    fonts="family=Gloock&family=Figtree:wght@400;500;600",
    vars="--bg:#f0edf5;--fg:#1c1930;--muted:#6b6680;--line:#d9d3e6;--acc:#5b4a9b;--acc-fg:#fff;--card:rgba(255,255,255,.6);--display:'Gloock',Georgia,serif;--dw:400;--sans:'Figtree',system-ui,sans-serif;--r:24px",
    css="""
.hero{position:relative;height:100svh;min-height:640px;overflow:hidden}
.hero canvas{position:absolute;inset:0;width:100%;height:100%}
.hero .in{position:absolute;inset:auto 0 0;padding-bottom:clamp(36px,7vh,80px);z-index:2;display:grid;grid-template-columns:1.3fr 1fr;align-items:end;gap:24px}
.hero h1{font-size:clamp(58px,9.6vw,176px);line-height:.88}
.hero .r{display:flex;flex-direction:column;gap:18px;align-items:flex-start;padding-bottom:10px}
.hero .r p{color:var(--muted);max-width:34ch}
.chipsrow{display:flex;gap:8px;flex-wrap:wrap}
.chipsrow span{background:rgba(255,255,255,.65);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);border:1px solid rgba(255,255,255,.9);border-radius:999px;padding:6px 14px;font-size:13px;font-weight:500}
@media (max-width:760px){.hero .in{grid-template-columns:1fr}.hero h1{font-size:clamp(52px,15vw,84px)}}
/* lista perla */
.plist{border-top:1px solid var(--fg)}
.prow{border-bottom:1px solid var(--fg);position:relative;isolation:isolate}
.prow::before{content:"";position:absolute;inset:0 calc(-1*max(18px,4vw));background:linear-gradient(100deg,#d9ccff,#ffd9ea 50%,#c9f3ea);transform:scaleY(0);transform-origin:bottom;transition:transform .55s cubic-bezier(.7,0,.2,1);z-index:-1}
.prow:hover::before,.prow.open::before{transform:scaleY(1);transform-origin:top}
.pr-h{all:unset;box-sizing:border-box;cursor:pointer;width:100%;display:grid;grid-template-columns:60px 1fr 40px;align-items:center;gap:16px;padding:clamp(18px,2.6vw,34px) 0}
.pr-n{font-weight:600;font-size:14px;color:var(--acc)}
.pr-t{font-family:var(--display);font-size:clamp(36px,5.4vw,90px);line-height:.95;transition:transform .5s cubic-bezier(.2,.8,.2,1)}
.prow:hover .pr-t{transform:translateX(14px)}
.pr-x{font-size:30px;justify-self:end;transition:transform .4s}
.prow.open .pr-x{transform:rotate(45deg)}
.pr-b{display:grid;grid-template-columns:260px 1fr;gap:28px;overflow:hidden;max-height:0;transition:max-height .7s cubic-bezier(.7,0,.2,1),padding .7s;padding:0 0 0 76px}
.prow.open .pr-b{max-height:520px;padding-bottom:30px}
.pr-b img{width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:18px}
.pr-b p{max-width:50ch;margin-bottom:14px}
.pr-b ul{list-style:none;padding:0;margin:0 0 20px;display:flex;flex-wrap:wrap;gap:8px}
.pr-b li{font-size:13px;border:1px solid rgba(28,25,48,.25);border-radius:999px;padding:5px 12px}
@media (max-width:760px){.pr-h{grid-template-columns:36px 1fr 30px}.pr-b{grid-template-columns:1fr;padding-left:0}}
.ghost-img{position:fixed;left:0;top:0;width:280px;aspect-ratio:4/5;border-radius:22px;overflow:hidden;pointer-events:none;z-index:40;opacity:0;transform:translate(-50%,-50%) scale(.85) rotate(-4deg);transition:opacity .35s,transform .5s cubic-bezier(.2,.8,.2,1);box-shadow:0 30px 70px rgba(28,25,48,.25)}
.ghost-img.on{opacity:1;transform:translate(-50%,-50%) scale(1) rotate(3deg)}
.ghost-img img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transition:opacity .3s}
.ghost-img img.on{opacity:1}
@media (pointer:coarse){.ghost-img{display:none}}
.cta::before{content:"";position:absolute;inset:12% 18%;border-radius:50%;background:conic-gradient(from 0deg,#cbb8ff,#ffd6e7,#b9f0e6,#fff2c7,#cbb8ff);filter:blur(80px);opacity:.7;animation:spin 18s linear infinite;z-index:-1}
.cta{isolation:isolate}
@keyframes spin{to{transform:rotate(360deg)}}
.voice{background:rgba(255,255,255,.65);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px)}
""",
    hero="""<section class="hero" id="hero"><canvas id="gl" aria-hidden="true"></canvas>
  <div class="in wrap"><h1 class="d" data-split data-split-now>Brillo<br>natural.</h1>
  <div class="r" data-reveal="up"><p class="eyebrow">Odontología estética · Nordelta</p><p>Diseño de sonrisa, alineadores invisibles e implantes, con resultados que se ven como vos.</p><div class="chipsrow"><span>Escaneo 3D</span><span>Presupuesto escrito</span><span>Cuotas</span></div><a class="btn" data-wa href="#">Agendar evaluación →</a></div></div>
</section>""",
    services=f"""<section class="sec wrap" id="tratamientos"><div class="sec-h"><div><p class="eyebrow">Tratamientos</p><h2 class="d" data-split>Elegí por dónde empezar.</h2></div><p>Tocá un tratamiento para ver el detalle.</p></div><div class="plist" id="plist">{rows}</div></section>
<div class="ghost-img" id="ghost" aria-hidden="true"></div>""",
    intro="Como el nácar, una sonrisa linda se construye en <em>capas finas</em> y con paciencia.",
    stats=(("10", "años en Nordelta"), ("1500", "sonrisas diseñadas"), ("4.9", "en Google")),
    docs=[("Dra. Milagros Quiroga", "Estética dental", "doc_w2"), ("Dr. Ramiro Ledesma", "Implantes y ortodoncia", "doc_m2")],
    cta="Hacé <em>brillar</em> tu sonrisa.", address="Av. de los Lagos 0000, Nordelta",
    js="""
// Lista: abre/cierra; en PC una foto sigue al cursor sobre la fila
const rowsEl = [...document.querySelectorAll(".prow")], ghost = document.getElementById("ghost");
const gi = rowsEl.map((r) => { const im = new Image(); im.src = r.querySelector("img").src; im.alt = ""; ghost.appendChild(im); return im; });
rowsEl.forEach((r, i) => {
  const b = r.querySelector(".pr-h");
  b.addEventListener("click", () => { const o = !r.classList.contains("open"); rowsEl.forEach((x) => { x.classList.remove("open"); x.querySelector(".pr-h").setAttribute("aria-expanded", "false"); }); if (o) { r.classList.add("open"); b.setAttribute("aria-expanded", "true"); } setTimeout(() => ScrollTrigger.refresh(), 750); });
  b.addEventListener("mouseenter", () => { if (r.classList.contains("open")) return; ghost.classList.add("on"); gi.forEach((im, j) => im.classList.toggle("on", j === i)); });
  b.addEventListener("mouseleave", () => ghost.classList.remove("on"));
});
let gx = 0, gy = 0, cx = 0, cy = 0; addEventListener("mousemove", (e) => { gx = e.clientX; gy = e.clientY; });
(function lp() { cx += (gx - cx) * .14; cy += (gy - cy) * .14; ghost.style.left = cx + "px"; ghost.style.top = cy + "px"; requestAnimationFrame(lp); })();
""",
    module="""
import { pearl } from "../_kit/fx/three-fx.js";
const fx = pearl(document.getElementById("gl"), { tint: 0xf7f3fb, x: 1.5 });
ScrollTrigger.create({ trigger: "#hero", start: "top top", end: "bottom top", onUpdate: (s) => fx.set(s.progress) });
""",
)
