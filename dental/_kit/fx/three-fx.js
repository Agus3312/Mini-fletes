// Módulos 3D reutilizables para las webs dentales (three.js r160 vía importmap "three").
// Cada función recibe un <canvas> y devuelve { set(p), shape(i), dispose() } según corresponda.
import * as THREE from "three";
import { RoomEnvironment } from "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/environments/RoomEnvironment.js";

const K = () => window.Kit || { dpr: () => Math.min(devicePixelRatio, 2), isTouch: false, reduce: false, visible: () => {} };

function base(canvas, { fov = 32, z = 10, alpha = true, env = false, clear } = {}) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha });
  renderer.setPixelRatio(K().dpr()); renderer.toneMapping = THREE.ACESFilmicToneMapping;
  if (clear !== undefined) renderer.setClearColor(clear);
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(fov, 1, .1, 200);
  camera.position.z = z;
  if (env) scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), .04).texture;
  const resize = () => { const w = canvas.clientWidth || innerWidth, h = canvas.clientHeight || innerHeight; renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix(); };
  resize(); addEventListener("resize", resize);
  let vis = true; K().visible(canvas, (v) => (vis = v));
  const loop = (fn) => { const clock = new THREE.Clock(); renderer.setAnimationLoop(() => { if (!vis) return; fn(clock.getElapsedTime()); renderer.render(scene, camera); }); };
  return { renderer, scene, camera, loop, resize };
}

// Corona dental con 4 cúspides (geometría compartida)
export function crownGeometry(s = 1) {
  const g = new THREE.SphereGeometry(1, 140, 110), p = g.attributes.position, d = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
  const cs = [0, 1, 2, 3].map((k) => { const a = Math.PI / 4 + k * Math.PI / 2; return new THREE.Vector3(Math.cos(a) * .62, 1, Math.sin(a) * .62).normalize(); });
  for (let i = 0; i < p.count; i++) {
    d.fromBufferAttribute(p, i).normalize(); let b = 0; cs.forEach((c) => (b += Math.exp(-(1 - d.dot(c)) * 38) * .2)); b -= Math.exp(-(1 - d.dot(up)) * 26) * .16;
    let x = d.x * (1 + b) * 1.1, y = d.y * (1 + b), z = d.z * (1 + b);
    y = y > 0 ? y * .66 : y * .55; if (y < 0) { const k = 1 - .45 * Math.min(1, -y / .55); x *= k; z *= k; }
    p.setXYZ(i, x * s, y * s, z * s);
  }
  g.computeVertexNormals(); return g;
}

/* Implante que se arma con el scroll: set(p) con p de 0 a 1 */
export function implant(canvas, o = {}) {
  const { scene, camera, loop } = base(canvas, { fov: 30, z: 12, env: true });
  const metal = new THREE.MeshStandardMaterial({ color: o.metal ?? 0xd8ccb4, metalness: 1, roughness: .26 });
  const ceramic = new THREE.MeshPhysicalMaterial({ color: 0xf8f4ec, roughness: .16, clearcoat: 1, clearcoatRoughness: .08, sheen: .5 });
  const key = new THREE.DirectionalLight(0xffffff, 1.3); key.position.set(4, 5, 4); scene.add(key);
  const rim = new THREE.DirectionalLight(o.rim ?? 0xffe2b8, 1.6); rim.position.set(-5, 2, -4); scene.add(rim);
  const screw = new THREE.Group();
  screw.add(new THREE.Mesh(new THREE.LatheGeometry([[0, -1.4], [.18, -1.38], [.32, -1.2], [.37, 0], [.4, .9], [.4, 1]].map(([x, y]) => new THREE.Vector2(x, y)), 64), metal));
  class Helix extends THREE.Curve { getPoint(t, v = new THREE.Vector3()) { const y = -1.25 + t * 2.1, r = .35 + t * .05, a = t * Math.PI * 18; return v.set(Math.cos(a) * r, y, Math.sin(a) * r); } }
  screw.add(new THREE.Mesh(new THREE.TubeGeometry(new Helix(), 600, .055, 8), metal));
  const hex = new THREE.Mesh(new THREE.CylinderGeometry(.3, .3, .14, 6), metal); hex.position.y = 1.07; screw.add(hex);
  const abut = new THREE.Mesh(new THREE.LatheGeometry([[0, 0], [.3, 0], [.34, .12], [.42, .3], [.34, .42], [.26, 1], [.2, 1.1], [0, 1.12]].map(([x, y]) => new THREE.Vector2(x, y)), 64), metal);
  const cr = new THREE.Mesh(crownGeometry(.72), ceramic);
  const gum = new THREE.Mesh(new THREE.TorusGeometry(.62, .12, 18, 80), new THREE.MeshStandardMaterial({ color: o.gum ?? 0xe7a9a0, roughness: .55, transparent: true, opacity: .9 }));
  gum.rotation.x = Math.PI / 2;
  const model = new THREE.Group(); model.add(screw, abut, cr, gum); scene.add(model);
  let p = 0, sp = 0;
  const ease = (t) => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2, seg = (a, b) => Math.min(1, Math.max(0, (sp - a) / (b - a)));
  loop((t) => {
    sp += (p - sp) * .1;
    const s1 = ease(seg(.05, .33)), s2 = ease(seg(.33, .6)), s3 = ease(seg(.6, .88));
    // vista explotada al inicio: las tres piezas separadas y visibles
    screw.position.y = THREE.MathUtils.lerp(-.95, 0, s1); screw.rotation.y = (1 - s1) * 6;
    abut.position.y = THREE.MathUtils.lerp(1.5, 1.05, s2); abut.rotation.y = (1 - s2) * 4;
    cr.position.y = THREE.MathUtils.lerp(3.0, 2.35, s3); cr.rotation.y = (1 - s3) * 3;
    gum.position.y = .95; gum.scale.setScalar(.5 + s1 * .5); gum.material.opacity = .9 * s1; gum.visible = s1 > .02;
    const wide = innerWidth / innerHeight > 1, sc = (wide ? (o.scale ?? 1) : (o.mScale ?? .78)) * (.8 + .2 * s1);
    model.scale.setScalar(sc); model.rotation.y = t * .25 + sp * Math.PI * 2; model.rotation.z = .1;
    model.position.set(wide ? (o.x ?? 2.2) : 0, (wide ? -.15 : (o.mY ?? 1.1)) - .75 * sc, 0);
  });
  return { set: (v) => (p = v) };
}

/* Perla líquida iridiscente */
export function pearl(canvas, o = {}) {
  const { scene, camera, loop } = base(canvas, { fov: 35, z: 6 });
  const noise = `vec3 mod289(vec3 x){return x-floor(x*(1./289.))*289.;}vec4 mod289(vec4 x){return x-floor(x*(1./289.))*289.;}vec4 permute(vec4 x){return mod289(((x*34.)+1.)*x);}vec4 taylorInvSqrt(vec4 r){return 1.79284291400159-.85373472095314*r;}
float snoise(vec3 v){const vec2 C=vec2(1./6.,1./3.);const vec4 D=vec4(0.,.5,1.,2.);vec3 i=floor(v+dot(v,C.yyy));vec3 x0=v-i+dot(i,C.xxx);vec3 g=step(x0.yzx,x0.xyz);vec3 l=1.-g;vec3 i1=min(g.xyz,l.zxy);vec3 i2=max(g.xyz,l.zxy);vec3 x1=x0-i1+C.xxx;vec3 x2=x0-i2+C.yyy;vec3 x3=x0-D.yyy;i=mod289(i);vec4 p=permute(permute(permute(i.z+vec4(0.,i1.z,i2.z,1.))+i.y+vec4(0.,i1.y,i2.y,1.))+i.x+vec4(0.,i1.x,i2.x,1.));float n_=.142857142857;vec3 ns=n_*D.wyz-D.xzx;vec4 j=p-49.*floor(p*ns.z*ns.z);vec4 x_=floor(j*ns.z);vec4 y_=floor(j-7.*x_);vec4 x=x_*ns.x+ns.yyyy;vec4 y=y_*ns.x+ns.yyyy;vec4 h=1.-abs(x)-abs(y);vec4 b0=vec4(x.xy,y.xy);vec4 b1=vec4(x.zw,y.zw);vec4 s0=floor(b0)*2.+1.;vec4 s1=floor(b1)*2.+1.;vec4 sh=-step(h,vec4(0.));vec4 a0=b0.xzyw+s0.xzyw*sh.xxyy;vec4 a1=b1.xzyw+s1.xzyw*sh.zzww;vec3 p0=vec3(a0.xy,h.x);vec3 p1=vec3(a0.zw,h.y);vec3 p2=vec3(a1.xy,h.z);vec3 p3=vec3(a1.zw,h.w);vec4 norm=taylorInvSqrt(vec4(dot(p0,p0),dot(p1,p1),dot(p2,p2),dot(p3,p3)));p0*=norm.x;p1*=norm.y;p2*=norm.z;p3*=norm.w;vec4 m=max(.6-vec4(dot(x0,x0),dot(x1,x1),dot(x2,x2),dot(x3,x3)),0.);m=m*m;return 42.*dot(m*m,vec4(dot(p0,x0),dot(p1,x1),dot(p2,x2),dot(p3,x3)));}`;
  const u = { uTime: { value: 0 }, uAmp: { value: .26 }, uMouse: { value: new THREE.Vector2() }, uTint: { value: new THREE.Color(o.tint ?? 0xf7f3fb) } };
  const mat = new THREE.ShaderMaterial({ uniforms: u,
    vertexShader: noise + `uniform float uTime; uniform float uAmp; uniform vec2 uMouse; varying vec3 vN; varying vec3 vV; varying float vD;
    float f(vec3 p){ return snoise(p*1.1+vec3(uTime*.18,uTime*.12,0.))*uAmp + snoise(p*2.6-uTime*.2)*uAmp*.35; }
    void main(){ vec3 n=normalize(position); float d=f(n+vec3(uMouse*.4,0.)); vec3 P=n*(1.+d);
      vec3 t=normalize(cross(n,vec3(0.,1.,0.)+1e-3)); vec3 b=normalize(cross(n,t)); float e=.01;
      vec3 Pt=normalize(n+t*e); Pt*=1.+f(Pt+vec3(uMouse*.4,0.)); vec3 Pb=normalize(n+b*e); Pb*=1.+f(Pb+vec3(uMouse*.4,0.));
      vN=normalize(normalMatrix*cross(Pt-P,Pb-P)); vec4 mv=modelViewMatrix*vec4(P,1.); vV=normalize(-mv.xyz); vD=d; gl_Position=projectionMatrix*mv; }`,
    fragmentShader: `varying vec3 vN; varying vec3 vV; varying float vD; uniform float uTime; uniform vec3 uTint;
    vec3 pal(float t){ return .5+.5*cos(6.28318*(vec3(1.)*t+vec3(.0,.33,.67))); }
    void main(){ vec3 n=normalize(vN); float fr=pow(1.-max(dot(n,vV),0.),2.2); vec3 irid=pal(fr*1.1+vD*1.6+uTime*.03);
      vec3 col=mix(uTint,irid*.55+.45,.55*fr+.18); vec3 L=normalize(vec3(.4,.8,.6)); vec3 H=normalize(L+vV);
      col+=pow(max(dot(n,H),0.),60.)*.9; col=mix(col,vec3(1.),fr*.25); gl_FragColor=vec4(col,1.); }` });
  const blob = new THREE.Mesh(new THREE.IcosahedronGeometry(1, K().isTouch ? 48 : 80), mat); scene.add(blob);
  const m = { x: 0, y: 0 }; addEventListener("pointermove", (e) => { m.x = e.clientX / innerWidth - .5; m.y = .5 - e.clientY / innerHeight; });
  let p = 0;
  loop((t) => {
    u.uTime.value = K().reduce ? 0 : t;
    u.uMouse.value.x += (m.x - u.uMouse.value.x) * .05; u.uMouse.value.y += (m.y - u.uMouse.value.y) * .05;
    u.uAmp.value = .24 + p * .35;
    const wide = innerWidth / innerHeight > 1;
    blob.position.set(wide ? (o.x ?? 1.5) : 0, wide ? (o.y ?? .2) : (o.mY ?? .9), 0); blob.scale.setScalar(wide ? (o.scale ?? 1.35) : (o.mScale ?? 1.05));
    blob.rotation.y = t * .1 + p * 1.5; blob.rotation.x = u.uMouse.value.y * .4;
  });
  return { set: (v) => (p = v) };
}

/* Partículas que cambian de forma: shape(i) 0=nube 1=diente 2=implante 3=alineador 4=sonrisa */
export function particles(canvas, o = {}) {
  const { scene, camera, loop } = base(canvas, { fov: 40, z: 8 });
  const N = K().isTouch ? 7000 : 15000, R = Math.random, V = new THREE.Vector3();
  const up = new THREE.Vector3(0, 1, 0), cusps = [0, 1, 2, 3].map((k) => { const a = Math.PI / 4 + k * Math.PI / 2; return new THREE.Vector3(Math.cos(a) * .62, 1, Math.sin(a) * .62).normalize(); });
  const cloud = () => { const r = 2.6 * Math.cbrt(R()), a = R() * 6.283, b = Math.acos(R() * 2 - 1); return V.set(r * Math.sin(b) * Math.cos(a), r * Math.cos(b) * .7, r * Math.sin(b) * Math.sin(a)); };
  const tooth = () => {
    if (R() < .62) { const d = new THREE.Vector3(R() * 2 - 1, R() * 2 - 1, R() * 2 - 1).normalize(); let b = 0; cusps.forEach((c) => (b += Math.exp(-(1 - d.dot(c)) * 38) * .2)); b -= Math.exp(-(1 - d.dot(up)) * 26) * .16;
      let x = d.x * (1 + b) * 1.12, y = d.y * (1 + b), z = d.z * (1 + b); y = y > 0 ? y * .62 : y * .5; if (y < 0) { const k = 1 - .16 * Math.min(1, -y / .5); x *= k; z *= k; } return V.set(x * 1.1, (y + .7) * 1.1, z * 1.1); }
    const s = R() < .5 ? -1 : 1, t = R(), rad = .42 * Math.pow(1 - t, .75), a = R() * 6.283; return V.set(s * .5 + Math.cos(a) * rad + s * t * .38, -t * 1.9, Math.sin(a) * rad).multiplyScalar(1.1).add(new THREE.Vector3(0, .65, 0)); };
  const implantS = () => { const q = R();
    if (q < .5) { const t = R(), y = -2 + t * 2.8, a = t * 6.283 * 9, r = .62 + t * .08; return V.set(Math.cos(a) * r, y, Math.sin(a) * r); }
    if (q < .8) { const y = -2.1 + R() * 2.9, a = R() * 6.283, r = .5 + (y + 2.1) / 2.9 * .1; return V.set(Math.cos(a) * r, y, Math.sin(a) * r); }
    const y = .9 + R() * 1.3, a = R() * 6.283, r = .55 - (y - .9) * .25; return V.set(Math.cos(a) * r, y, Math.sin(a) * r); };
  const aligner = () => { const a = (R() - .5) * Math.PI * 1.15, rr = 2.2 + (R() - .5) * .5, h = (R() - .5) * .7; const bump = .08 * Math.abs(Math.sin(a * 9)); return V.set(Math.sin(a) * (rr + bump), h, Math.cos(a) * (rr + bump) - 1.6).applyAxisAngle(new THREE.Vector3(1, 0, 0), .55); };
  const top = (x) => .95 - .02 * x * x, bot = (x) => -1.35 + .29 * x * x;
  const smile = (i) => { const k = i % 10;
    if (k < 3) { const x = (R() * 2 - 1) * 2.72, y = (k === 0 ? top(x) + .06 : bot(x) - .06) + (R() - .5) * .14; return V.set(x, y, -.18 * x * x); }
    if (k < 8) { const c = Math.floor(R() * 7) - 3, x = c * .74 + (R() - .5) * .62, y = Math.max(bot(x) + .08, top(x) - .08 - R() * .85); return V.set(x, y, -.18 * x * x + .05); }
    const c = Math.floor(R() * 6) - 2.5, x = c * .62 + (R() - .5) * .52, y = Math.min(top(x) - .95, bot(x) + .1 + R() * .45); return V.set(x, y, -.18 * x * x); };
  const fns = [cloud, tooth, implantS, aligner, smile];
  const g = new THREE.BufferGeometry();
  const shapes = fns.map((f) => { const a = new Float32Array(N * 3); for (let i = 0; i < N; i++) { const p = f(i); a.set([p.x, p.y, p.z], i * 3); } return a; });
  g.setAttribute("position", new THREE.BufferAttribute(shapes[0].slice(), 3));
  g.setAttribute("from", new THREE.BufferAttribute(shapes[0].slice(), 3));
  g.setAttribute("to", new THREE.BufferAttribute(shapes[0].slice(), 3));
  const rnd = new Float32Array(N); for (let i = 0; i < N; i++) rnd[i] = R(); g.setAttribute("rnd", new THREE.BufferAttribute(rnd, 1));
  const c1 = new THREE.Color(o.c1 ?? 0x9cc2ff), c2 = new THREE.Color(o.c2 ?? 0xfff8ee);
  const u = { uMix: { value: 1 }, uTime: { value: 0 }, uSize: { value: (o.size ?? 2.2) * K().dpr() }, uC1: { value: c1 }, uC2: { value: c2 }, uMouse: { value: new THREE.Vector3(99, 99, 0) } };
  const mat = new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, blending: o.light ? THREE.NormalBlending : THREE.AdditiveBlending,
    vertexShader: `attribute vec3 from; attribute vec3 to; attribute float rnd; uniform float uMix; uniform float uTime; uniform float uSize; uniform vec3 uMouse; varying float vA; varying float vR;
    void main(){ float d=clamp(uMix*1.25-rnd*.25,0.,1.); d=d*d*(3.-2.*d); vec3 p=mix(from,to,d); float tr=sin(d*3.14159);
      p+=vec3(sin(rnd*40.+uTime),cos(rnd*33.+uTime*.8),sin(rnd*21.-uTime))*tr*.6 + vec3(sin(uTime*.6+rnd*6.28),cos(uTime*.5+rnd*6.28),0.)*.015;
      vec3 dm=p-uMouse; float m=exp(-dot(dm,dm)*1.5); p+=normalize(dm+1e-4)*m*.35;
      vec4 mv=modelViewMatrix*vec4(p,1.); gl_Position=projectionMatrix*mv; gl_PointSize=uSize*(.6+rnd*.9)*(7./-mv.z); vA=.55+.45*rnd; vR=rnd; }`,
    fragmentShader: `uniform vec3 uC1; uniform vec3 uC2; varying float vA; varying float vR; void main(){ float d=length(gl_PointCoord-.5); if(d>.5) discard; gl_FragColor=vec4(mix(uC1,uC2,vR), smoothstep(.5,0.,d)*vA*.9); }` });
  const pts = new THREE.Points(g, mat); scene.add(pts);
  let cur = 0;
  const shape = (i) => {
    if (i === cur) return; const pos = g.attributes.position.array, from = g.attributes.from, to = g.attributes.to;
    // parte desde donde está ahora
    const d = Math.min(1, Math.max(0, u.uMix.value)); for (let k = 0; k < N * 3; k++) from.array[k] = from.array[k] + (to.array[k] - from.array[k]) * d;
    to.array.set(shapes[i]); from.needsUpdate = to.needsUpdate = true; cur = i; u.uMix.value = 0;
  };
  const ray = new THREE.Raycaster(), plane = new THREE.Plane(new THREE.Vector3(0, 0, 1), 0), mp = new THREE.Vector2(9, 9), hit = new THREE.Vector3();
  addEventListener("pointermove", (e) => mp.set(e.clientX / innerWidth * 2 - 1, -(e.clientY / innerHeight) * 2 + 1));
  const st = { x: 0, y: 0, s: 1 };
  loop((t) => {
    u.uTime.value = t; u.uMix.value = Math.min(1.2, u.uMix.value + .012);
    const wide = innerWidth / innerHeight > 1;
    const tx = wide ? (o.x ?? 2.2) : 0, ty = wide ? 0 : (o.mY ?? 1.2), ts = wide ? (o.scale ?? 1) : (o.mScale ?? .62);
    st.x += (tx - st.x) * .05; st.y += (ty - st.y) * .05; st.s += (ts - st.s) * .05;
    pts.position.set(st.x, st.y, 0); pts.scale.setScalar(st.s);
    pts.rotation.y = cur === 4 || cur === 3 ? Math.sin(t * .4) * .35 : t * .2; pts.rotation.x = Math.sin(t * .2) * .1;
    ray.setFromCamera(mp, camera); if (ray.ray.intersectPlane(plane, hit)) pts.worldToLocal(u.uMouse.value.copy(hit));
  });
  return { shape, place: (x) => (o.x = x) };
}

/* Pasillo 3D de fotos (world scroll): set(p) con p de 0 a 1 */
export function corridor(canvas, photos, o = {}) {
  const bg = new THREE.Color(o.bg ?? 0x0a0d12);
  const { scene, camera, loop } = base(canvas, { fov: 55, z: 4, alpha: false, clear: bg });
  scene.fog = new THREE.Fog(bg, 6, o.fog ?? 34);
  const LEN = o.len ?? 90, loader = new THREE.TextureLoader(); loader.setCrossOrigin("anonymous");
  const planes = [], narrow = () => innerWidth / innerHeight < 1;
  const place = (m) => { const d = m.userData, ar = d.ar || .8, w = d.w * (narrow() ? .62 : 1); m.scale.set(w, w / ar, 1); m.position.set(d.side * (narrow() ? 1.15 : 3.4), d.y, d.z); m.rotation.y = d.ry; };
  photos.forEach((src, i) => {
    const side = i % 2 ? 1 : -1, mat = new THREE.MeshBasicMaterial({ color: bg.clone().offsetHSL(0, 0, .08) });
    const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), mat);
    m.userData = { side, z: -6 - i * (LEN - 10) / photos.length, w: 2.4 + (i % 3) * .6, ry: -side * .35, y: ((i * 37) % 5 - 2) * .35 };
    loader.load(src, (tex) => { tex.colorSpace = THREE.SRGBColorSpace; mat.map = tex; mat.color.set(0xffffff); mat.needsUpdate = true; m.userData.ar = tex.image.width / tex.image.height; place(m); });
    const fr = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.PlaneGeometry(1.06, 1.06)), new THREE.LineBasicMaterial({ color: o.line ?? 0xc3a676, transparent: true, opacity: .5 }));
    m.add(fr); place(m); scene.add(m); planes.push(m);
  });
  addEventListener("resize", () => planes.forEach(place));
  const n = K().isTouch ? 800 : 2000, pos = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) pos.set([(Math.random() - .5) * 16, (Math.random() - .5) * 9, -Math.random() * LEN], i * 3);
  scene.add(new THREE.Points(new THREE.BufferGeometry().setAttribute("position", new THREE.BufferAttribute(pos, 3)), new THREE.PointsMaterial({ color: o.dust ?? 0xe8d9bc, size: .03, transparent: true, opacity: .7 })));
  for (let c = 1; c <= (o.rings ?? 4); c++) { const r = new THREE.Mesh(new THREE.TorusGeometry(3.4, .012, 8, 160), new THREE.MeshBasicMaterial({ color: o.line ?? 0xc3a676, transparent: true, opacity: .5 })); r.position.z = -c * (LEN / ((o.rings ?? 4) + 1)); scene.add(r); }
  let p = 0, sp = 0; const mouse = { x: 0, y: 0 };
  addEventListener("pointermove", (e) => { mouse.x = e.clientX / innerWidth - .5; mouse.y = e.clientY / innerHeight - .5; });
  loop((t) => {
    sp += (p - sp) * .08; camera.position.z = 4 - sp * (LEN - 6);
    camera.position.x += (mouse.x * .8 - camera.position.x) * .05; camera.position.y += (-mouse.y * .5 + Math.sin(t * .5) * .05 - camera.position.y) * .05;
    camera.rotation.y = -mouse.x * .08; planes.forEach((m, i) => (m.position.y = m.userData.y + Math.sin(t * .6 + i) * .08));
  });
  return { set: (v) => (p = v), get progress() { return sp; } };
}
