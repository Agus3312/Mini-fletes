# 11 · Sonría — inicio con la palabra calada (de la 09) + servicios en carrusel horizontal fijado (de la 02)
cards = "".join(f'''<article class="hcard"><figure><img src="{IMG(t['img'],1200)}" alt="{t['n']}" loading="lazy"></figure>
<div class="hc-b"><span class="hc-n">0{i+1}</span><h3>{t['n']}</h3><p>{t['p']}</p><ul>{''.join(f'<li>{c}</li>' for c in t['chips'])}</ul><a class="lnk" data-wa="Hola! Quiero consultar por {t['s'].lower()}." href="#">Consultar →</a></div></article>''' for i, t in enumerate(TREATS))

SITE = dict(
    n=11, name="Sonría Odontología", area="Belgrano", logo="SONRÍA", concept="palabra calada sobre la foto + servicios en carrusel horizontal",
    fonts="family=Big+Shoulders+Display:wght@700;800;900&family=Manrope:wght@400;500;600;700",
    vars="--bg:#f4f7f7;--fg:#0c2233;--muted:#5a6b78;--line:#d3dcdf;--acc:#0f9d8f;--acc-fg:#fff;--card:#fff;--display:'Big Shoulders Display',Impact,sans-serif;--dw:800;--sans:'Manrope',system-ui,sans-serif",
    css="""
.d{text-transform:uppercase;letter-spacing:-.005em;line-height:.88}
.hd .logo{font-weight:900;letter-spacing:.04em}
.hero{height:240vh;position:relative}
.hero-pin{position:sticky;top:0;height:100svh;overflow:hidden}
.ph-full{position:absolute;inset:0;background:url('""" + IMG(P["smile_red"], 2000) + """') center 38%/cover}
.knock{position:absolute;inset:0;width:100%;height:100%;transform-origin:50% 50%;will-change:transform}
.knock text{font-family:var(--display);font-weight:900;letter-spacing:-.01em}
.h-top{position:absolute;top:92px;left:0;right:0;display:flex;justify-content:space-between;gap:20px;font-size:13px;font-weight:600;text-transform:uppercase;letter-spacing:.06em}
.h-bot{position:absolute;bottom:26px;left:0;right:0;display:flex;justify-content:space-between;align-items:end;gap:20px;flex-wrap:wrap}
.h-bot p{max-width:34ch;color:var(--muted)}
.h-card{position:absolute;left:0;right:0;bottom:7vh;z-index:3;text-align:center;color:#fff;opacity:0}
.h-card h1{font-family:var(--display);font-weight:900;text-transform:uppercase;font-size:clamp(44px,7vw,110px);line-height:.88;text-shadow:0 6px 40px rgba(0,0,0,.35)}
@media (max-width:700px){.h-top{flex-direction:column;top:84px}.h-bot{bottom:86px}}
/* carrusel horizontal */
.hz{background:var(--fg);color:#e9f1f2;overflow:hidden}
.hz .sec-h{padding-top:clamp(70px,8vw,110px);margin-bottom:0}
.hz .sec-h p{color:#9fb2bf}
.hz-track{display:flex;gap:clamp(16px,2.4vw,32px);padding-block:clamp(36px,5vw,64px);width:max-content}
.hcard{width:min(84vw,980px);flex:none;display:grid;grid-template-columns:1.1fr 1fr;background:#12304a;border-radius:24px;overflow:hidden;min-height:min(64svh,560px)}
.hcard figure{overflow:hidden}.hcard img{width:100%;height:100%;object-fit:cover;transition:transform 1.2s cubic-bezier(.2,.8,.2,1)}
.hcard:hover img{transform:scale(1.05)}
.hc-b{padding:clamp(22px,3.4vw,48px);display:flex;flex-direction:column;justify-content:flex-end;gap:14px}
.hc-n{font-family:var(--display);font-weight:900;font-size:clamp(60px,7vw,110px);line-height:.8;color:var(--acc)}
.hcard h3{font-family:var(--display);font-weight:800;text-transform:uppercase;font-size:clamp(36px,4vw,64px);line-height:.9}
.hcard p{color:#b9c9d3}
.hcard ul{list-style:none;padding:0;margin:0;display:flex;flex-wrap:wrap;gap:8px}
.hcard li{font-size:13px;border:1px solid #2e5172;border-radius:999px;padding:5px 12px}
.lnk{color:#7ee0d4;font-weight:600;text-decoration:none}
.hz-bar{height:3px;background:#22425f;margin:0 0 clamp(40px,6vw,70px)}
.hz-bar i{display:block;height:100%;background:var(--acc);transform-origin:0;transform:scaleX(0)}
@media (max-width:760px){.hcard{grid-template-columns:1fr;grid-template-rows:46% 54%;min-height:72svh}}
""",
    hero=f"""<section class="hero" id="hero"><div class="hero-pin">
  <div class="ph-full" id="pf" role="img" aria-label="Paciente sonriendo"></div>
  <svg class="knock" id="knock" aria-hidden="true"><defs><mask id="km"><rect width="100%" height="100%" fill="#fff"/><text id="kt" x="50%" y="52%" text-anchor="middle" dominant-baseline="central" fill="#000">SONRÍA</text></mask></defs><rect width="100%" height="100%" fill="#f4f7f7" mask="url(#km)"/></svg>
  <div class="h-top wrap"><span>Odontología · Belgrano</span><span>Implantes / Alineadores / Estética</span></div>
  <div class="h-bot wrap"><p>Planificación digital, presupuesto cerrado por escrito y un equipo que te explica todo.</p><a class="btn" data-wa href="#">Agendar evaluación →</a></div>
  <div class="h-card wrap" id="hcard"><h1>Tu sonrisa,<br>sin vueltas.</h1></div>
</div></section>""",
    services=f"""<section class="hz" id="tratamientos"><div class="sec-h wrap"><div><p class="eyebrow" style="color:#7ee0d4">Tratamientos</p><h2 class="d">Lo que hacemos</h2></div><p>Deslizá para recorrer los cuatro →</p></div>
<div class="hz-track wrap" id="track">{cards}</div><div class="wrap"><div class="hz-bar"><i id="hzbar"></i></div></div></section>""",
    intro="Somos un equipo chico en Belgrano. Escaneamos, <em>planificamos en 3D</em> y recién después empezamos.",
    docs=[("Dra. Valeria Sosa", "Implantología", "doc_w"), ("Dr. Martín Ríos", "Ortodoncia", "doc_m")],
    cta="¿Arrancamos?", address="Av. Cabildo 0000, Belgrano",
    js="""
if (!Kit.reduce) {
  const kt = document.getElementById("kt"), fit = () => kt.setAttribute("font-size", Math.round(innerWidth * (innerWidth < 700 ? .36 : .33)));
  fit(); addEventListener("resize", fit);
  gsap.from("#knock", { yPercent: 25, opacity: 0, duration: 1.4, ease: "expo.out" });
  gsap.timeline({ scrollTrigger: { trigger: "#hero", start: "top top", end: "bottom bottom", scrub: true } })
    .to(".h-top,.h-bot", { opacity: 0, duration: .1 }, 0)
    .to("#knock", { scale: 26, ease: "power3.in", duration: .4 }, 0)
    .to("#knock", { opacity: 0, duration: .05 }, .36)
    .to("#hcard", { opacity: 1, y: -20, duration: .25 }, .45)
    .fromTo("#pf", { clipPath: "inset(0% 0% 0% 0% round 0px)" }, { clipPath: "inset(10% 6% 10% 6% round 30px)", ease: "power2.inOut", duration: .4 }, .6);
  const track = document.getElementById("track"), dist = () => track.scrollWidth - innerWidth;
  gsap.to(track, { x: () => -dist(), ease: "none", scrollTrigger: { trigger: ".hz", start: "top top", end: () => "+=" + dist(), pin: true, scrub: 1, invalidateOnRefresh: true, onUpdate: (s) => (document.getElementById("hzbar").style.transform = `scaleX(${s.progress})`) } });
}
""",
)
