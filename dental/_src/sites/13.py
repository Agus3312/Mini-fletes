# 13 · Lente — lupa que sigue al cursor sobre la foto (sin distorsión, solo aumento) + servicios que te "zambullen" (zoom-through)
dives = "".join(f'''<div class="dive" data-i="{i}"><figure><img src="{IMG(t['img'],1800)}" alt="{t['n']}" loading="lazy"></figure>
<div class="dv-b wrap"><span class="eyebrow">0{i+1} / 04</span><h3 class="d">{t['n']}</h3><p>{t['p']}</p><a class="btn" data-wa="Hola! Quiero consultar por {t['s'].lower()}." href="#">Consultar</a></div></div>''' for i, t in enumerate(TREATS))

SITE = dict(
    n=13, name="Lente Dental", area="Palermo", logo="lente", concept="lupa de aumento sobre la foto + servicios con zoom de inmersión",
    fonts="family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&family=Inter:wght@400;500;600",
    vars="--bg:#f6f5f2;--fg:#121618;--muted:#64696c;--line:#dcdad4;--acc:#2a6f86;--acc-fg:#fff;--card:#fff;--display:'Newsreader',Georgia,serif;--dw:500;--sans:'Inter',system-ui,sans-serif",
    css="""
.hd .logo{font-style:italic;font-size:28px}
.hero{min-height:100svh;display:grid;grid-template-columns:1fr 1.05fr;gap:clamp(20px,4vw,60px);align-items:center;padding-top:90px;padding-bottom:40px}
.hero h1{font-size:clamp(56px,7.6vw,132px);line-height:.92;margin:16px 0 22px}
.hero h1 em{color:var(--acc)}
.hero p.lead{color:var(--muted);max-width:38ch;margin-bottom:28px}
.lens-box{position:relative;aspect-ratio:4/5;border-radius:28px;overflow:hidden;cursor:none;box-shadow:0 30px 80px rgba(18,22,24,.15)}
.lens-box img{width:100%;height:100%;object-fit:cover}
.lens{position:absolute;width:190px;height:190px;border-radius:50%;pointer-events:none;border:3px solid #fff;box-shadow:0 12px 40px rgba(0,0,0,.3),inset 0 0 0 1px rgba(0,0,0,.08);background-repeat:no-repeat;transform:translate(-50%,-50%)}
.lens::after{content:"×2,5";position:absolute;right:14px;bottom:12px;font-size:11px;font-weight:600;color:#fff;background:rgba(18,22,24,.55);padding:3px 7px;border-radius:999px}
.lens-cap{position:absolute;left:18px;bottom:16px;color:#fff;font-size:13px;font-weight:500;background:rgba(18,22,24,.45);backdrop-filter:blur(8px);padding:7px 12px;border-radius:999px}
@media (max-width:820px){.hero{grid-template-columns:1fr}.lens-box{order:-1;aspect-ratio:1/1}.lens{width:140px;height:140px}}
/* zambullida */
.dives{position:relative}
.dive{height:100svh;position:sticky;top:0;overflow:hidden;display:flex;align-items:flex-end}
.dive figure{position:absolute;inset:0;margin:0;will-change:transform,clip-path}
.dive img{width:100%;height:100%;object-fit:cover}
.dive figure::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,0) 30%,rgba(10,14,16,.78))}
.dv-b{position:relative;z-index:2;color:#fff;padding-bottom:clamp(40px,8vh,90px);max-width:760px}
.dv-b .eyebrow{color:#bfe3ee}
.dv-b h3{font-size:clamp(48px,7vw,120px);margin:12px 0 14px}
.dv-b p{color:#e3e8ea;max-width:46ch;margin-bottom:22px}
.dv-b .btn{background:#fff;color:var(--fg)}
.dives-h{padding-block:clamp(90px,12vw,160px) clamp(40px,5vw,60px)}
""",
    hero=f"""<section class="hero wrap">
  <div><p class="eyebrow" data-reveal="fade">Clínica dental · Palermo</p><h1 class="d" data-split data-split-now>Miramos cada <em>detalle</em> de cerca.</h1>
  <p class="lead" data-reveal="up">Diagnóstico con aumento, escaneo 3D y tratamientos planificados al milímetro: implantes, alineadores y estética.</p>
  <div data-reveal="up" style="display:flex;gap:12px;flex-wrap:wrap"><a class="btn" data-wa href="#">Agendar evaluación</a><a class="btn ghost" href="#tratamientos">Ver tratamientos</a></div></div>
  <div class="lens-box" id="lbox" data-reveal="clip"><img src="{IMG(P['smile_white'],1400)}" alt="Paciente sonriendo"><span class="lens" id="lens"></span><span class="lens-cap">Mové el cursor: así trabajamos</span></div>
</section>""",
    services=f"""<section id="tratamientos"><div class="dives-h wrap sec-h"><div><p class="eyebrow">Tratamientos</p><h2 class="d" data-split>Entrá en cada uno.</h2></div><p>Seguí bajando: cada tratamiento se abre a pantalla completa.</p></div><div class="dives">{dives}</div></section>""",
    intro="Trabajamos con <em>aumento óptico</em> y registros digitales. Lo que no se ve a simple vista también se planifica.",
    docs=[("Dra. Clara Benítez", "Estética y rehabilitación", "doc_w"), ("Dr. Julián Ferro", "Implantes y ortodoncia", "doc_m")],
    cta="Veámoslo de <em>cerca</em>.", address="Gorriti 0000, Palermo",
    js="""
// Lupa: aumenta la foto (sin deformarla) donde está el cursor; en celular se mueve sola
const box = document.getElementById("lbox"), lens = document.getElementById("lens"), Z = 2.5;
const img = box.querySelector("img"); lens.style.backgroundImage = `url(${img.currentSrc || img.src})`;
const L = { x: .55, y: .62, tx: .55, ty: .62 };
box.addEventListener("pointermove", (e) => { const r = box.getBoundingClientRect(); L.tx = (e.clientX - r.left) / r.width; L.ty = (e.clientY - r.top) / r.height; });
let t0 = performance.now();
(function lp(t) {
  if (Kit.isTouch) { const k = (t - t0) / 1000; L.tx = .5 + .2 * Math.sin(k * .7); L.ty = .62 + .08 * Math.sin(k * 1.1); }
  L.x += (L.tx - L.x) * .12; L.y += (L.ty - L.y) * .12;
  const r = box.getBoundingClientRect(), lw = lens.offsetWidth;
  lens.style.left = L.x * r.width + "px"; lens.style.top = L.y * r.height + "px";
  lens.style.backgroundSize = `${r.width * Z}px ${r.height * Z}px`;
  lens.style.backgroundPosition = `${-(L.x * r.width * Z - lw / 2)}px ${-(L.y * r.height * Z - lw / 2)}px`;
  requestAnimationFrame(lp);
})(t0);
// Zambullida: cada tratamiento entra como una ventana que crece hasta llenar la pantalla
if (!Kit.reduce) document.querySelectorAll(".dive").forEach((d, i) => {
  const fig = d.querySelector("figure"), body = d.querySelector(".dv-b");
  gsap.fromTo(fig, { clipPath: "inset(22% 26% 22% 26% round 32px)", scale: 1.15 }, { clipPath: "inset(0% 0% 0% 0% round 0px)", scale: 1, ease: "none", scrollTrigger: { trigger: d, start: "top bottom", end: "top top", scrub: true } });
  gsap.from(body, { opacity: 0, y: 50, ease: "none", scrollTrigger: { trigger: d, start: "top 40%", end: "top 5%", scrub: true } });
});
""",
)
