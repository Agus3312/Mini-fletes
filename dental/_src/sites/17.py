# 17 · Dial — portada que se achica (de la 02) + servicios en una rueda que gira con el scroll
spokes = "".join(f'''<figure class="spoke" style="--a:{i*90}deg"><img src="{IMG(t['img'],700)}" alt="{t['n']}" loading="lazy"></figure>''' for i, t in enumerate(TREATS))
infos = "".join(f'''<div class="dinfo{' on' if i == 0 else ''}"><span class="eyebrow">0{i+1} / 04</span><h3 class="d">{t['n']}</h3><p>{t['p']}</p><a class="btn" data-wa="Hola! Quiero consultar por {t['s'].lower()}." href="#">Consultar</a></div>''' for i, t in enumerate(TREATS))

SITE = dict(
    n=17, name="Dial Odontología", area="Villa Urquiza", logo="Dial", concept="portada que se achica + rueda de servicios que gira",
    fonts="family=DM+Serif+Display:ital@0;1&family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,600",
    vars="--bg:#eef3f1;--fg:#0f2a2a;--muted:#5b6f6c;--line:#cfdcd8;--acc:#138a7e;--acc-fg:#fff;--card:#fff;--display:'DM Serif Display',Georgia,serif;--dw:400;--sans:'DM Sans',system-ui,sans-serif",
    css="""
.hero{height:200vh;position:relative}
.hero-pin{position:sticky;top:0;height:100svh;overflow:hidden;display:grid;place-items:center}
.hframe{position:absolute;inset:0;overflow:hidden}
.hframe img{width:100%;height:100%;object-fit:cover;object-position:50% 30%}
.hframe::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(15,42,42,.15),rgba(15,42,42,.55))}
.htitle{position:relative;z-index:2;text-align:center;color:#fff;padding:0 16px}
.htitle h1{font-size:clamp(60px,12vw,220px);line-height:.88}
.htitle h1 em{color:#9ff0e4}
.htitle p{margin-top:18px;font-weight:500}
.hcta{position:absolute;bottom:84px;left:0;right:0;display:flex;justify-content:center;z-index:2}
/* rueda */
.dial{height:400vh;position:relative}
.dial-pin{position:sticky;top:0;height:100svh;overflow:hidden;display:grid;grid-template-columns:1fr 1fr;align-items:center}
.wheel{position:relative;width:min(68vh,40vw);aspect-ratio:1;justify-self:center}
.wheel .ring{position:absolute;inset:0;border-radius:50%;border:1px dashed var(--line)}
.wheel .rot{position:absolute;inset:0;will-change:transform}
.spoke{position:absolute;left:50%;top:50%;width:30%;aspect-ratio:1;margin:0;border-radius:50%;overflow:hidden;transform:translate(-50%,-50%) rotate(var(--a)) translateY(-110%) rotate(calc(-1*var(--a)));box-shadow:0 20px 50px rgba(15,42,42,.18);border:6px solid #fff;transition:filter .5s}
.spoke img{width:100%;height:100%;object-fit:cover;will-change:transform}
.wheel .hub{position:absolute;inset:36%;border-radius:50%;background:var(--acc);color:#fff;display:grid;place-items:center;text-align:center;font-family:var(--display);font-size:clamp(28px,3vw,48px);line-height:1}
.wheel .pointer{position:absolute;left:50%;top:-4%;width:2px;height:8%;background:var(--acc);transform:translateX(-50%)}
.dinfos{display:grid;max-width:480px}
.dinfo{grid-area:1/1;opacity:0;transform:translateY(20px);transition:opacity .5s,transform .6s;pointer-events:none}
.dinfo.on{opacity:1;transform:none;pointer-events:auto}
.dinfo h3{font-size:clamp(40px,5vw,84px);margin:10px 0 14px}
.dinfo p{color:var(--muted);margin-bottom:20px}
.dial-h{position:absolute;top:96px;left:max(18px,4vw);right:0}
@media (max-width:820px){.dial-pin{grid-template-columns:1fr;grid-template-rows:1fr auto;padding-top:80px}.wheel{width:min(86vw,52svh);margin:0;align-self:end}.dinfos{padding-bottom:90px}.dial-h{display:none}.dinfo h3{font-size:38px}}
""",
    hero=f"""<section class="hero" id="hero"><div class="hero-pin">
  <div class="hframe" id="hframe"><img src="{IMG(P['portrait_c'],2000)}" alt="Paciente"></div>
  <div class="htitle"><p class="eyebrow" style="color:#c9f3ea">Odontología · Villa Urquiza</p><h1 class="d" data-split data-split-now>Todo gira<br>en torno a <em>vos</em>.</h1><p>Implantes · Alineadores · Estética · Rehabilitación</p></div>
  <div class="hcta"><a class="btn" data-wa href="#">Agendar evaluación →</a></div>
</div></section>""",
    services=f"""<section class="dial" id="tratamientos"><div class="dial-pin wrap">
  <div class="dial-h"><p class="eyebrow">Tratamientos</p></div>
  <div class="wheel"><span class="ring"></span><div class="rot" id="rot">{spokes}</div><div class="hub" id="hub">01</div><span class="pointer"></span></div>
  <div class="dinfos">{infos}</div>
</div></section>""",
    intro="Turnos largos, escaneo 3D y <em>presupuesto escrito</em>. La rueda gira alrededor tuyo, no al revés.",
    docs=[("Dra. Agustina Paredes", "Estética dental", "doc_w2"), ("Dr. Lucas Ibarra", "Implantes y ortodoncia", "doc_m")],
    cta="Demos la <em>primera vuelta</em>.", address="Av. Triunvirato 0000, Villa Urquiza",
    js="""
if (!Kit.reduce) {
  gsap.timeline({ scrollTrigger: { trigger: "#hero", start: "top top", end: "bottom bottom", scrub: true } })
    .to("#hframe", { clipPath: "inset(18% 24% 18% 24% round 40px)", ease: "none" }, 0)
    .to("#hframe img", { scale: 1.15, ease: "none" }, 0);
  // Rueda: 4 servicios, cada cuarto de scroll gira 90°
  const infos = [...document.querySelectorAll(".dinfo")], spokes = [...document.querySelectorAll(".spoke img")], hub = document.getElementById("hub");
  ScrollTrigger.create({ trigger: "#tratamientos", start: "top top", end: "bottom bottom", scrub: .6, onUpdate: (s) => {
    const p = s.progress * 3, k = Math.round(p);
    gsap.set("#rot", { rotate: -p * 90 }); spokes.forEach((im) => gsap.set(im, { rotate: p * 90 }));
    infos.forEach((el, i) => el.classList.toggle("on", i === k)); hub.textContent = "0" + (k + 1);
    document.querySelectorAll(".spoke").forEach((sp, i) => (sp.style.filter = i === k ? "none" : "grayscale(.8) brightness(.95)"));
  } });
}
""",
)
