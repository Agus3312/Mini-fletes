# 19 · Ventana — portada con mosaico de fotos que se aleja (zoom-out) + servicios en pantalla dividida con foto fija que cambia con una cortina
tiles = ["clinic_a", "aligner", "doc_w", "smile_white", "implant", "lounge", "portrait_b", "scan", "clinic_b"]
grid = "".join(f'<figure class="t{i}"><img src="{IMG(P[k],900)}" alt="" loading="{"eager" if i == 4 else "lazy"}"></figure>' for i, k in enumerate(tiles))
media = "".join(f'<img class="sw{" on" if i == 0 else ""}" src="{IMG(t["img"],1400)}" alt="{t["n"]}" loading="lazy">' for i, t in enumerate(TREATS))
items = "".join(f'''<div class="sitem" data-i="{i}"><span class="eyebrow">0{i+1}</span><h3 class="d">{t['n']}</h3><p>{t['p']}</p><ul>{''.join(f'<li>{c}</li>' for c in t['chips'])}</ul><a class="lnk" data-wa="Hola! Quiero consultar por {t['s'].lower()}." href="#">Consultar →</a></div>''' for i, t in enumerate(TREATS))

SITE = dict(
    n=19, name="Ventana Dental", area="Núñez", logo="Ventana", concept="mosaico que se aleja + pantalla dividida con cortina",
    fonts="family=Spectral:ital,wght@0,500;1,500&family=Work+Sans:wght@400;500;600",
    vars="--bg:#f5f6f4;--fg:#172024;--muted:#5f6a6e;--line:#d6dcda;--acc:#2f7563;--acc-fg:#fff;--card:#fff;--display:'Spectral',Georgia,serif;--dw:500;--sans:'Work Sans',system-ui,sans-serif",
    css="""
.hero{height:260vh;position:relative}
.hero-pin{position:sticky;top:0;height:100svh;overflow:hidden;display:grid;place-items:center}
.mosaic{position:absolute;left:50%;top:50%;width:min(150vw,2100px);display:grid;grid-template-columns:repeat(3,1fr);gap:14px;transform:translate(-50%,-50%) scale(3);transform-origin:50% 50%;will-change:transform}
.mosaic figure{margin:0;aspect-ratio:4/3;border-radius:18px;overflow:hidden}
.mosaic img{width:100%;height:100%;object-fit:cover}
@media (max-width:700px){.mosaic{width:300vw;grid-template-columns:repeat(3,1fr)}.mosaic figure{aspect-ratio:3/4}}
.hcopy{position:relative;z-index:2;text-align:center;padding:0 16px;color:#fff;text-shadow:0 4px 40px rgba(0,0,0,.45)}
.hcopy h1{font-size:clamp(54px,9vw,160px);line-height:.92}
.hcopy h1 em{font-style:italic}
.hcopy p{margin-top:16px;font-weight:500}
.veil{position:absolute;inset:0;background:radial-gradient(ellipse at center,rgba(23,32,36,.35),rgba(23,32,36,.1) 60%);z-index:1}
.hbtn{position:absolute;z-index:2;bottom:84px;left:0;right:0;display:flex;justify-content:center}
/* pantalla dividida */
.split{display:grid;grid-template-columns:1fr 1fr;gap:clamp(24px,5vw,80px)}
.smedia{position:sticky;top:90px;height:calc(100svh - 120px);border-radius:24px;overflow:hidden;align-self:start}
.smedia img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;clip-path:inset(100% 0 0 0);transition:clip-path 1s cubic-bezier(.7,0,.2,1)}
.smedia img.on{clip-path:inset(0 0 0 0)}
.smedia img.gone{clip-path:inset(0 0 100% 0)}
.sitem{min-height:85svh;display:flex;flex-direction:column;justify-content:center;opacity:.3;transition:opacity .5s}
.sitem.on{opacity:1}
.sitem h3{font-size:clamp(40px,5vw,84px);margin:10px 0 14px}
.sitem p{color:var(--muted);max-width:44ch}
.sitem ul{list-style:none;padding:0;margin:16px 0;display:flex;flex-wrap:wrap;gap:8px}
.sitem li{font-size:13px;border:1px solid var(--line);border-radius:999px;padding:5px 12px}
.lnk{color:var(--acc);font-weight:600;text-decoration:none}
@media (max-width:820px){.split{grid-template-columns:1fr}.smedia{top:70px;height:44svh;z-index:2}.sitem{min-height:70svh;justify-content:flex-start;padding-top:20px}}
""",
    hero=f"""<section class="hero" id="hero"><div class="hero-pin">
  <div class="mosaic" id="mosaic">{grid}</div><span class="veil" id="veil"></span>
  <div class="hcopy" id="hcopy"><p class="eyebrow" style="color:#d6f0e8">Clínica dental · Núñez</p><h1 class="d" data-split data-split-now>Una <em>ventana</em> a tu nueva sonrisa.</h1><p>Scrolleá para conocer la clínica</p></div>
  <div class="hbtn"><a class="btn" data-wa href="#">Agendar evaluación →</a></div>
</div></section>""",
    services=f"""<section class="sec wrap" id="tratamientos"><div class="sec-h"><div><p class="eyebrow">Tratamientos</p><h2 class="d" data-split>Uno por uno.</h2></div></div>
<div class="split"><div class="smedia" id="smedia">{media}</div><div>{items}</div></div></section>""",
    intro="Una clínica luminosa en Núñez, con <em>tecnología digital</em> y tiempo para explicarte cada paso.",
    docs=[("Dra. Sofía Arce", "Estética y rehabilitación", "doc_w"), ("Dr. Nicolás Paz", "Implantología", "doc_m2")],
    cta="Abrí la <em>ventana</em>.", address="Av. del Libertador 0000, Núñez",
    js="""
if (!Kit.reduce) {
  // El mosaico arranca muy cerca (solo la foto central) y se aleja hasta mostrar toda la clínica
  gsap.timeline({ scrollTrigger: { trigger: "#hero", start: "top top", end: "bottom bottom", scrub: true } })
    .to("#mosaic", { scale: () => innerWidth < 700 ? .55 : .62, ease: "power2.inOut" }, 0)
    .to("#hcopy", { opacity: 0, y: -30, duration: .25 }, .05)
    .to("#veil", { opacity: 0, duration: .3 }, .1);
}
// Pantalla dividida: la foto cambia con una cortina cuando entra cada tratamiento
const imgs = [...document.querySelectorAll(".sw")], its = [...document.querySelectorAll(".sitem")]; let cur = 0;
its.forEach((it, i) => ScrollTrigger.create({ trigger: it, start: "top 55%", end: "bottom 55%", onToggle: (s) => {
  if (!s.isActive) return; its.forEach((x, j) => x.classList.toggle("on", j === i));
  if (i === cur) return; imgs.forEach((im, j) => { im.classList.remove("gone"); if (j === cur) im.classList.add("gone"); im.classList.toggle("on", j === i); }); cur = i; } }));
its[0].classList.add("on");
""",
)
