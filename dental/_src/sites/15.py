# 15 · Foco — linterna de color (de la 03) en una portada que se achica a un marco (de la 02) + carrusel con luz en cada tratamiento
cards = "".join(f'''<article class="fcard"><div class="fimg"><img class="g" src="{IMG(t['img'],1200)}" alt="" loading="lazy"><img class="c" src="{IMG(t['img'],1200)}" alt="{t['n']}" loading="lazy"></div>
<div class="fc-b"><span class="eyebrow">0{i+1}</span><h3 class="d">{t['n']}</h3><p>{t['p']}</p><a class="lnk" data-wa="Hola! Quiero consultar por {t['s'].lower()}." href="#">Consultar por WhatsApp →</a></div></article>''' for i, t in enumerate(TREATS))

SITE = dict(
    n=15, name="Foco Clínica Dental", area="Recoleta", logo="Foco", concept="linterna de color en portada que se achica + carrusel iluminado",
    fonts="family=Young+Serif&family=Inter:wght@400;500;600",
    vars="--bg:#f1eee8;--fg:#171615;--muted:#6a665f;--line:#dbd5ca;--acc:#8a6a2e;--acc-fg:#fff;--card:#fbf9f5;--display:'Young Serif',Georgia,serif;--dw:400;--sans:'Inter',system-ui,sans-serif",
    css="""
.hero{height:230vh;position:relative}
.hero-pin{position:sticky;top:0;height:100svh;overflow:hidden;display:grid;place-items:center}
.frame{position:absolute;inset:0;overflow:hidden;will-change:clip-path}
.frame img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 28%}
.frame .bw{filter:grayscale(1) brightness(.55) contrast(1.05)}
.frame .col{-webkit-mask-image:radial-gradient(circle var(--r,200px) at var(--x,62%) var(--y,40%),#000 0,#000 45%,transparent 100%);mask-image:radial-gradient(circle var(--r,200px) at var(--x,62%) var(--y,40%),#000 0,#000 45%,transparent 100%)}
.h-copy{position:absolute;inset:auto 0 0;padding-bottom:clamp(36px,7vh,80px);color:#fff;z-index:2}
.h-copy h1{font-size:clamp(56px,9.4vw,170px);line-height:.9;max-width:12ch;text-shadow:0 4px 40px rgba(0,0,0,.35)}
.h-copy .row{display:flex;gap:22px;align-items:center;margin-top:24px;flex-wrap:wrap}
.h-copy p{max-width:36ch;color:#eee9df}
.h-after{position:absolute;inset:auto 0 0;padding:0 18px 11vh;text-align:center;opacity:0;pointer-events:none;z-index:3}
.h-after h2{font-size:clamp(32px,4vw,64px);max-width:20ch;line-height:1.05}
.h-after h2 em{color:var(--acc)}
.h-after .lbl{margin-bottom:12px}
.h-after h2{margin:0 auto}
/* carrusel con luz */
.fz{overflow:hidden}
.ftrack{display:flex;gap:clamp(16px,2.4vw,30px);width:max-content;padding-bottom:clamp(40px,6vw,70px)}
.fcard{width:min(80vw,520px);flex:none}
.fimg{position:relative;aspect-ratio:4/5;border-radius:22px;overflow:hidden;margin-bottom:18px;cursor:none}
.fimg img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.fimg .g{filter:grayscale(1) brightness(.7)}
.fimg .c{-webkit-mask-image:radial-gradient(circle 150px at var(--x,50%) var(--y,45%),#000 0,#000 40%,transparent 100%);mask-image:radial-gradient(circle 150px at var(--x,50%) var(--y,45%),#000 0,#000 40%,transparent 100%)}
.fcard h3{font-size:clamp(30px,3vw,46px);margin:8px 0 10px}
.fcard p{color:var(--muted);max-width:44ch}
.lnk{display:inline-block;margin-top:12px;color:var(--acc);font-weight:600;text-decoration:none}
.fbar{height:2px;background:var(--line)}.fbar i{display:block;height:100%;background:var(--acc);transform-origin:0;transform:scaleX(0)}
""",
    hero=f"""<section class="hero" id="hero"><div class="hero-pin">
  <div class="frame" id="frame"><img class="bw" src="{IMG(P['portrait_a'],2000)}" alt=""><img class="col" id="col" src="{IMG(P['portrait_a'],2000)}" alt="Retrato de paciente"></div>
  <div class="h-copy wrap" id="hcopy"><p class="eyebrow" style="color:#e9d6ab">Clínica dental · Recoleta</p><h1 class="d" data-split data-split-now>Ponemos el foco en vos.</h1>
  <div class="row"><a class="btn" data-wa href="#">Agendar evaluación</a><p>Implantes, alineadores y estética dental con planificación digital.</p></div></div>
  <div class="h-after" id="hafter"><p class="eyebrow lbl">Nuestra forma de trabajar</p><h2 class="d">Primero entendemos tu caso. <em>Después</em>, lo tratamos.</h2></div>
</div></section>""",
    services=f"""<section class="sec fz" id="tratamientos"><div class="sec-h wrap"><div><p class="eyebrow">Tratamientos</p><h2 class="d" data-split>Bajo la luz.</h2></div><p>Pasá el dedo o el mouse sobre cada foto para iluminarla.</p></div>
<div class="ftrack wrap" id="ftrack">{cards}</div><div class="wrap"><div class="fbar"><i id="fbar"></i></div></div></section>""",
    intro="Un equipo chico, turnos largos y <em>presupuesto cerrado</em> por escrito antes de empezar.",
    docs=[("Dra. Inés Larralde", "Implantología", "doc_w"), ("Dr. Tomás Viale", "Ortodoncia y estética", "doc_m2")],
    cta="Encendé tu <em>sonrisa</em>.", address="Av. Alvear 0000, Recoleta",
    js="""
// Linterna en portada
const frame = document.getElementById("frame"); const L = { x: innerWidth * .6, y: innerHeight * .38, tx: innerWidth * .6, ty: innerHeight * .38 };
document.getElementById("hero").addEventListener("pointermove", (e) => { L.tx = e.clientX; L.ty = e.clientY; });
let t0 = performance.now();
(function lp(t) { if (Kit.isTouch) { const k = (t - t0) / 1000; L.tx = innerWidth * (.5 + .22 * Math.sin(k * .6)); L.ty = innerHeight * (.34 + .1 * Math.sin(k * .9)); }
  L.x += (L.tx - L.x) * .1; L.y += (L.ty - L.y) * .1; const r = frame.getBoundingClientRect();
  frame.style.setProperty("--x", (L.x - r.left) + "px"); frame.style.setProperty("--y", (L.y - r.top) + "px"); requestAnimationFrame(lp); })(t0);
if (!Kit.reduce) {
  gsap.fromTo(frame, { "--r": "120px" }, { "--r": "240px", duration: 2.2, ease: "expo.out" });
  gsap.timeline({ scrollTrigger: { trigger: "#hero", start: "top top", end: "bottom bottom", scrub: true } })
    .to("#hcopy", { opacity: 0, y: -40, duration: .25 }, 0)
    .to(frame, { clipPath: () => innerWidth < 700 ? "inset(13% 8% 42% 8% round 24px)" : "inset(11% 30% 36% 30% round 26px)", duration: .6, ease: "power2.inOut" }, .1)
    .to(frame, { "--r": "900px", duration: .5 }, .2)
    .to("#hafter", { opacity: 1, duration: .25 }, .55);
  // Carrusel horizontal fijado
  const tr = document.getElementById("ftrack"), dist = () => tr.scrollWidth - innerWidth;
  gsap.to(tr, { x: () => -dist(), ease: "none", scrollTrigger: { trigger: ".fz", start: "top top", end: () => "+=" + dist(), pin: true, scrub: 1, invalidateOnRefresh: true, onUpdate: (s) => (document.getElementById("fbar").style.transform = `scaleX(${s.progress})`) } });
}
// Luz en cada foto de tratamiento
document.querySelectorAll(".fimg").forEach((f, i) => {
  f.addEventListener("pointermove", (e) => { const r = f.getBoundingClientRect(); f.style.setProperty("--x", (e.clientX - r.left) + "px"); f.style.setProperty("--y", (e.clientY - r.top) + "px"); });
  if (Kit.isTouch) { let t = i; (function lp() { t += .015; f.style.setProperty("--x", (50 + 25 * Math.sin(t)) + "%"); f.style.setProperty("--y", (45 + 15 * Math.cos(t * 1.3)) + "%"); requestAnimationFrame(lp); })(); }
});
""",
)
