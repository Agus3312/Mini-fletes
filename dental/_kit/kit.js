/* Kit compartido: scroll suave (Lenis) + GSAP ScrollTrigger + revelados + WhatsApp + navegador entre webs.
   Requiere cargar antes: gsap, ScrollTrigger y lenis (UMD). Uso: Kit.init({ n: 3, total: 10, wa: "5491100000000" }) */
(function () {
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const isTouch = matchMedia("(pointer: coarse)").matches;

  function splitWords(el) {
    if (el.dataset.splitDone) return [];
    const words = [];
    const walk = (node) => {
      [...node.childNodes].forEach((n) => {
        if (n.nodeType === 3) {
          const frag = document.createDocumentFragment();
          n.textContent.split(/(\s+)/).forEach((part) => {
            if (!part) return;
            if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(part)); return; }
            const line = document.createElement("span"); line.className = "k-line";
            const w = document.createElement("span"); w.className = "k-word"; w.textContent = part;
            line.appendChild(w); frag.appendChild(line); words.push(w);
          });
          n.replaceWith(frag);
        } else if (n.nodeType === 1 && n.tagName !== "BR") walk(n);
      });
    };
    walk(el); el.dataset.splitDone = 1; return words;
  }

  const Kit = {
    reduce, isTouch, lenis: null,
    init(opts = {}) {
      document.documentElement.classList.add("k-js");
      const { gsap, ScrollTrigger, Lenis } = window;
      if (gsap && ScrollTrigger) gsap.registerPlugin(ScrollTrigger);

      if (!reduce && window.Lenis && opts.smooth !== false) {
        this.lenis = new Lenis({ lerp: opts.lerp ?? 0.09, smoothWheel: true });
        if (ScrollTrigger) this.lenis.on("scroll", ScrollTrigger.update);
        gsap.ticker.add((t) => this.lenis.raf(t * 1000));
        gsap.ticker.lagSmoothing(0);
        document.querySelectorAll('a[href^="#"]').forEach((a) => a.addEventListener("click", (e) => {
          const id = a.getAttribute("href"); if (id.length < 2) return;
          const t = document.querySelector(id); if (!t) return;
          e.preventDefault(); this.lenis.scrollTo(t, { offset: opts.anchorOffset ?? 0 });
        }));
      }

      // Texto que entra palabra por palabra
      document.querySelectorAll("[data-split]").forEach((el) => {
        const words = splitWords(el);
        if (reduce || !gsap) return;
        const immediate = el.hasAttribute("data-split-now");
        gsap.from(words, {
          yPercent: 110, rotate: el.dataset.split === "tilt" ? 6 : 0, duration: 1.1, ease: "expo.out",
          stagger: Math.min(0.06, 0.6 / words.length), delay: immediate ? (+el.dataset.delay || 0.15) : 0,
          scrollTrigger: immediate ? null : { trigger: el, start: "top 88%" },
        });
      });

      if (!reduce && gsap) {
        gsap.utils.toArray('[data-reveal="up"]').forEach((el) => gsap.to(el, { opacity: 1, y: 0, duration: 1, ease: "power3.out", scrollTrigger: { trigger: el, start: "top 97%" } }));
        gsap.utils.toArray('[data-reveal="fade"]').forEach((el) => gsap.to(el, { opacity: 1, duration: 1.2, ease: "power2.out", scrollTrigger: { trigger: el, start: "top 97%" } }));
        gsap.utils.toArray('[data-reveal="clip"]').forEach((el) => {
          gsap.to(el, { clipPath: "inset(0% 0 0 0)", duration: 1.4, ease: "expo.inOut", scrollTrigger: { trigger: el, start: "top 85%" } });
          const img = el.querySelector("img");
          if (img) gsap.fromTo(img, { scale: 1.25 }, { scale: 1, duration: 1.8, ease: "expo.out", scrollTrigger: { trigger: el, start: "top 85%" } });
        });
        gsap.utils.toArray("[data-parallax]").forEach((el) => {
          const amt = parseFloat(el.dataset.parallax) || 0.2;
          gsap.fromTo(el, { yPercent: -amt * 50 }, { yPercent: amt * 50, ease: "none", scrollTrigger: { trigger: el.parentElement, start: "top bottom", end: "bottom top", scrub: true } });
        });
        gsap.utils.toArray("[data-count]").forEach((el) => {
          const end = parseFloat(el.dataset.count), dec = (el.dataset.count.split(".")[1] || "").length, o = { v: 0 };
          gsap.to(o, { v: end, duration: 2, ease: "power2.out", scrollTrigger: { trigger: el, start: "top 90%" }, onUpdate: () => (el.textContent = o.v.toFixed(dec)) });
        });
      } else {
        document.querySelectorAll("[data-count]").forEach((el) => (el.textContent = el.dataset.count));
      }

      // WhatsApp
      const wa = opts.wa || "5491100000000";
      document.querySelectorAll("[data-wa]").forEach((a) => {
        a.href = "https://wa.me/" + wa + "?text=" + encodeURIComponent(a.dataset.wa || "Hola! Quiero pedir un turno de evaluación.");
        a.target = "_blank"; a.rel = "noopener";
      });

      // Menú móvil
      document.querySelectorAll("[data-nav-toggle]").forEach((b) => b.addEventListener("click", () => {
        const open = document.documentElement.classList.toggle("nav-open");
        b.setAttribute("aria-expanded", open);
        if (this.lenis) open ? this.lenis.stop() : this.lenis.start();
      }));
      document.querySelectorAll("[data-nav] a").forEach((a) => a.addEventListener("click", () => {
        document.documentElement.classList.remove("nav-open"); this.lenis && this.lenis.start();
      }));

      // Secciones comunes: header sólido al bajar y línea de proceso que se llena
      const hd = document.querySelector(".hd");
      if (hd) { const on = () => hd.classList.toggle("solid", scrollY > 40); on(); addEventListener("scroll", on, { passive: true }); }
      if (gsap && !reduce) document.querySelectorAll(".steps").forEach((st) => {
        const fill = st.querySelector(".fill"); if (!fill) return;
        const vert = () => innerWidth <= 820;
        gsap.fromTo(fill, { scaleX: vert() ? 1 : 0, scaleY: vert() ? 0 : 1 }, { scaleX: 1, scaleY: 1, ease: "none", scrollTrigger: { trigger: st, start: "top 75%", end: "bottom 60%", scrub: true } });
        st.querySelectorAll("li").forEach((li, i) => gsap.from(li, { opacity: 0, y: 24, duration: .8, delay: i * .1, scrollTrigger: { trigger: st, start: "top 80%" } }));
      });
      if (opts.n) this.switcher(opts.n, opts.total || 20);
      window.addEventListener("load", () => window.ScrollTrigger && ScrollTrigger.refresh());
      return this;
    },
    splitWords,
    switcher(n, total) {
      const pad = (x) => String(x).padStart(2, "0");
      const prev = n > 1 ? n - 1 : total, next = n < total ? n + 1 : 1;
      const nav = document.createElement("nav");
      nav.className = "k-switch"; nav.setAttribute("aria-label", "Navegar entre webs");
      nav.innerHTML = `<a href="../${pad(prev)}/" aria-label="Web anterior">←</a><a href="../../">Galería</a><span class="k-n">${pad(n)} / ${pad(total)}</span><a href="../${pad(next)}/" aria-label="Web siguiente">→</a>`;
      document.body.appendChild(nav);
    },
    // Pausa un loop de render cuando el canvas no está a la vista
    visible(el, cb) {
      const io = new IntersectionObserver(([e]) => cb(e.isIntersecting), { rootMargin: "100px" });
      io.observe(el); return io;
    },
    dpr() { return Math.min(window.devicePixelRatio || 1, isTouch ? 1.5 : 2); },
  };
  window.Kit = Kit;
})();
