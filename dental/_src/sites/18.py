# 18 · Telón — la palabra SONRISA se parte en dos como un telón y descubre la foto + servicios en un mazo de cartas que se desliza
deck = "".join(f'''<article class="card" data-i="{i}"><img src="{IMG(t['img'],900)}" alt="{t['n']}" draggable="false" loading="lazy"><div class="cb"><span class="eyebrow">0{i+1} / 04</span><h3 class="d">{t['n']}</h3><p>{t['p']}</p></div></article>''' for i, t in enumerate(TREATS))

SITE = dict(
    n=18, name="Telón Estudio Dental", area="Martínez", logo="TELÓN", concept="telón tipográfico que se abre + mazo de cartas deslizable",
    fonts="family=Unbounded:wght@500;700&family=Inter:wght@400;500;600",
    vars="--bg:#faf8f4;--fg:#18202b;--muted:#646b73;--line:#e0dcd3;--acc:#1d4f8f;--acc-fg:#fff;--card:#fff;--display:'Unbounded',system-ui,sans-serif;--dw:600;--sans:'Inter',system-ui,sans-serif",
    css="""
.d{letter-spacing:-.03em;line-height:.95}
.hd .logo{font-weight:700;letter-spacing:.06em;font-size:20px}
.hero{height:220vh;position:relative}
.hero-pin{position:sticky;top:0;height:100svh;overflow:hidden}
.hp{position:absolute;inset:0;overflow:hidden}
.hp img{width:100%;height:100%;object-fit:cover;object-position:50% 35%;transform:scale(1.25)}
.half{position:absolute;left:0;right:0;height:50%;background:var(--bg);display:flex;justify-content:center;overflow:hidden;z-index:2;will-change:transform}
.half.t{top:0;align-items:flex-end}.half.b{bottom:0;align-items:flex-start}
.half span{font-family:var(--display);font-weight:700;font-size:21vw;line-height:.74;letter-spacing:-.05em;color:var(--fg);white-space:nowrap}
.half.t span{transform:translateY(50%)}.half.b span{transform:translateY(-50%)}
.hmeta{position:absolute;z-index:3;left:0;right:0;top:86px;display:flex;justify-content:space-between;font-size:13px;font-weight:600}
.hlast{position:absolute;z-index:1;inset:auto 0 0;padding-bottom:clamp(40px,8vh,90px);color:#fff;display:flex;justify-content:space-between;align-items:end;gap:20px;flex-wrap:wrap}
.hlast h1{font-size:clamp(40px,6vw,96px);max-width:14ch;text-shadow:0 4px 30px rgba(0,0,0,.35)}
@media (max-width:700px){.half span{font-size:22vw}.hmeta{flex-direction:column;gap:4px}}
/* mazo */
.decksec{display:grid;grid-template-columns:1fr 1fr;gap:clamp(24px,5vw,80px);align-items:center}
.deck{position:relative;width:min(420px,82vw);aspect-ratio:3/4.2;justify-self:center;touch-action:pan-y}
.card{position:absolute;inset:0;border-radius:26px;overflow:hidden;background:var(--card);box-shadow:0 24px 60px rgba(24,32,43,.18);cursor:grab;user-select:none;will-change:transform;transition:transform .5s cubic-bezier(.2,.8,.2,1),opacity .4s}
.card:active{cursor:grabbing}
.card img{width:100%;height:58%;object-fit:cover;pointer-events:none}
.card .cb{padding:20px 22px}
.card h3{font-size:clamp(22px,2vw,28px);margin:8px 0}
.card p{color:var(--muted);font-size:14px}
.dctl{display:flex;gap:10px;align-items:center;margin-top:24px}
.dctl button{all:unset;cursor:pointer;width:52px;height:52px;border-radius:50%;border:1px solid var(--line);display:grid;place-items:center;font-size:20px;transition:background .3s}
.dctl button:hover{background:var(--fg);color:var(--bg)}
.dctl button:focus-visible{outline:2px solid var(--acc);outline-offset:3px}
.dcount{font-family:var(--display);font-size:14px;margin-left:8px}
.dsel{margin-top:30px}
.dsel h3{font-size:clamp(34px,4vw,64px);margin-bottom:12px}
.dsel ul{list-style:none;padding:0;margin:0 0 22px;display:flex;flex-wrap:wrap;gap:8px}
.dsel li{font-size:13px;border:1px solid var(--line);border-radius:999px;padding:5px 12px}
@media (max-width:820px){.decksec{grid-template-columns:1fr}.deck{order:-1}}
""",
    hero=f"""<section class="hero" id="hero"><div class="hero-pin">
  <div class="hp"><img id="hpi" src="{IMG(P['man_smile'],2000)}" alt="Paciente sonriendo"></div>
  <div class="hlast wrap"><h1 class="d">Se abre el telón de tu nueva sonrisa.</h1><a class="btn" data-wa href="#">Agendar evaluación →</a></div>
  <div class="half t" id="ht"><span>SONRISA</span></div><div class="half b" id="hb"><span>SONRISA</span></div>
  <div class="hmeta wrap"><span>Estudio dental · Martínez</span><span>Implantes / Alineadores / Estética</span></div>
</div></section>""",
    services=f"""<section class="sec wrap" id="tratamientos"><div class="decksec">
  <div><p class="eyebrow">Tratamientos</p><h2 class="d" style="font-size:clamp(40px,5.4vw,90px);margin:12px 0 18px" data-split>Deslizá las cartas.</h2><p style="color:var(--muted);max-width:40ch">Arrastrá la carta de arriba (o usá las flechas) para conocer cada tratamiento.</p>
    <div class="dctl"><button id="dprev" aria-label="Anterior">←</button><button id="dnext" aria-label="Siguiente">→</button><span class="dcount" id="dcount">01 / 04</span></div>
    <div class="dsel" id="dsel"></div></div>
  <div class="deck" id="deck">{deck}</div>
</div></section>""",
    intro="Un estudio de autor en Martínez. Cada tratamiento se diseña, se <em>muestra</em> y se presupuesta antes de empezar.",
    docs=[("Dra. Lorena Aguirre", "Implantología", "doc_w2"), ("Dr. Gonzalo Peña", "Ortodoncia y estética", "doc_m2")],
    cta="Que empiece la <em>función</em>.", address="Av. Santa Fe 0000, Martínez",
    js="""
const T = """ + str([[t["n"], t["chips"], t["s"]] for t in TREATS]).replace("'", '"') + """;
if (!Kit.reduce) {
  gsap.timeline({ scrollTrigger: { trigger: "#hero", start: "top top", end: "bottom bottom", scrub: true } })
    .to("#ht", { yPercent: -100, ease: "power2.inOut" }, 0).to("#hb", { yPercent: 100, ease: "power2.inOut" }, 0)
    .to("#hpi", { scale: 1, ease: "none" }, 0).to(".hmeta", { opacity: 0, duration: .2 }, 0).from(".hlast", { opacity: 0, y: 30, duration: .3 }, .55);
}
// Mazo de cartas
const deck = document.getElementById("deck"); let order = [...deck.querySelectorAll(".card")], idx = 0;
const sel = document.getElementById("dsel"), cnt = document.getElementById("dcount");
function layout() {
  order.forEach((c, i) => { c.style.zIndex = 10 - i; c.style.transform = `translateY(${i * 14}px) scale(${1 - i * .05}) rotate(${i ? (i % 2 ? 3 : -3) : 0}deg)`; c.style.opacity = i > 2 ? 0 : 1; });
  const t = T[+order[0].dataset.i]; cnt.textContent = "0" + (+order[0].dataset.i + 1) + " / 04";
  sel.innerHTML = `<h3 class="d">${t[0]}</h3><ul>${t[1].map((c) => `<li>${c}</li>`).join("")}</ul><a class="btn" href="https://wa.me/5491100000000?text=${encodeURIComponent("Hola! Quiero consultar por " + t[2].toLowerCase() + ".")}" target="_blank" rel="noopener">Consultar</a>`;
}
function next(dir = 1) { const top = order[0]; top.style.transform = `translateX(${dir * 120}%) rotate(${dir * 18}deg)`; top.style.opacity = 0;
  setTimeout(() => { order.push(order.shift()); layout(); }, 280); }
function prev() { order.unshift(order.pop()); layout(); }
document.getElementById("dnext").onclick = () => next(1); document.getElementById("dprev").onclick = prev;
let sx = 0, dx = 0, drag = false;
deck.addEventListener("pointerdown", (e) => { drag = true; sx = e.clientX; dx = 0; order[0].style.transition = "none"; deck.setPointerCapture(e.pointerId); });
deck.addEventListener("pointermove", (e) => { if (!drag) return; dx = e.clientX - sx; order[0].style.transform = `translateX(${dx}px) rotate(${dx / 18}deg)`; });
const end = () => { if (!drag) return; drag = false; order[0].style.transition = ""; if (Math.abs(dx) > 90) next(Math.sign(dx)); else layout(); };
deck.addEventListener("pointerup", end); deck.addEventListener("pointercancel", end);
layout();
""",
)
