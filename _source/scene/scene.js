// HQ world: the 3D scene behind the HQ page. Built with: see _source/scene/README.md
// Holds NO personal data. index.html passes everything in through update().
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { Reflector } from 'three/examples/jsm/objects/Reflector.js';

const { sin, cos, abs, min, max, pow, hypot, PI, floor } = Math;
const clamp = (x, a = 0, b = 1) => min(b, max(a, x));
const lerp = (a, b, t) => a + (b - a) * t;
const sstep = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const C = h => new THREE.Color(h);

/* ---------- noise ---------- */
const hash = (x, y) => { let h = (x * 374761393 + y * 668265263) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967295; };
const vnoise = (x, y) => { const xi = floor(x), yi = floor(y), xf = x - xi, yf = y - yi, u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
  return lerp(lerp(hash(xi, yi), hash(xi + 1, yi), u), lerp(hash(xi, yi + 1), hash(xi + 1, yi + 1), u), v); };
const fbm = (x, y, o = 5) => { let a = .5, s = 0; for (let i = 0; i < o; i++) { s += a * vnoise(x, y); x = x * 2.03 + 17.1; y = y * 2.03 + 9.7; a *= .5; } return s; };
const ridged = (x, y, o = 5) => { let a = .55, s = 0; for (let i = 0; i < o; i++) { const n = 1 - abs(vnoise(x, y) * 2 - 1); s += a * n * n; x = x * 2.1 + 31.7; y = y * 2.1 + 11.3; a *= .48; } return s; };
let seed = 7; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };

/* ---------- mountain shape ---------- */
const TOP = 21, PX = 0, PZ = -1.5;
const coneH = (x, z) => 24.5 * pow(max(0, 1 - hypot(x * .92, z) / 31), 1.28);
const pathXZ = new THREE.CatmullRomCurve3([[3, 28.6], [4.6, 25], [9.4, 21.2], [6.6, 17.6], [-3, 17.2], [-10, 13.6], [-5.2, 10.6], [4, 10.9], [9.2, 7.4], [6.2, 4.7], [2.2, 4.4]].map(p => V3(p[0], 0, p[1])), false, 'catmullrom', .55);
const PN = 260, PP = [];
{ let y = .35; for (let i = 0; i <= PN; i++) { const p = pathXZ.getPointAt(i / PN); PP.push(p); }
  const raw = PP.map(p => coneH(p.x, p.z)); let m = .35; for (let i = 0; i <= PN; i++) { m = max(m + .012, raw[i]); PP[i].y = m; }
  for (let k = 0; k < 30; k++) for (let i = 1; i < PN; i++) PP[i].y = (PP[i - 1].y + PP[i].y * 2 + PP[i + 1].y) / 4;
  const y0 = PP[0].y, y1 = PP[PN].y; PP.forEach(p => { p.y = .45 + (p.y - y0) / (y1 - y0) * (TOP - .45); }); }
const pathAt = t => { const f = clamp(t) * PN, i = min(PN - 1, floor(f)); return PP[i].clone().lerp(PP[i + 1], f - i); };
const nearPath = (x, z) => { let d = 1e9, y = 0; for (let i = 0; i <= PN; i += 2) { const p = PP[i], q = (p.x - x) ** 2 + (p.z - z) ** 2; if (q < d) { d = q; y = p.y; } } return [Math.sqrt(d), y]; };
function height(x, z) {
  const r = hypot(x * .92, z), back = -z / (r + .001), side = abs(x) / (r + .001);
  let h = coneH(x, z);
  const rough = sstep(3, 12, r);
  h += (ridged(x * .085 + 3, z * .085 + 8) - .42) * 9 * rough * sstep(33, 20, r);
  h += (fbm(x * .32, z * .32, 4) - .47) * 2 * rough;
  h -= sstep(23, 34, r) * 2.6;                                            // down into the lake
  const shore = sstep(30, 72, r) * max(sstep(-.25, .55, back), sstep(.72, .98, side) * sstep(38, 66, r) * .75);
  h += shore * (7 + ridged(x * .04 + 9, z * .04, 5) * 24);                // hills round the lake
  h = lerp(TOP, h, sstep(4.6, 8.2, hypot(x - PX, z - PZ)));
  const [d, y] = nearPath(x, z); h = lerp(y - .06, h, sstep(.75, 2.7, d));
  return h;
}

/* ---------- fog that lies low on the water (all standard materials) ---------- */
const mist = { value: .5 };
THREE.ShaderChunk.fog_pars_vertex = `#ifdef USE_FOG
 varying float vFogDepth; varying float vWY;
#endif`;
THREE.ShaderChunk.fog_vertex = `#ifdef USE_FOG
 vFogDepth = - mvPosition.z;
 { vec4 wp4 = vec4( transformed, 1.0 );
 #ifdef USE_INSTANCING
  wp4 = instanceMatrix * wp4;
 #endif
  vWY = ( modelMatrix * wp4 ).y; }
#endif`;
THREE.ShaderChunk.fog_pars_fragment = `#ifdef USE_FOG
 uniform vec3 fogColor; varying float vFogDepth; varying float vWY; uniform float fogDensity;
#endif`;
THREE.ShaderChunk.fog_fragment = `#ifdef USE_FOG
 float low = exp( - max( vWY, 0.0 ) * 0.17 );
 float fd = fogDensity * ( 0.62 + 1.25 * low );
 float fogFactor = 1.0 - exp( - fd * fd * vFogDepth * vFogDepth );
 gl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, fogFactor );
#endif`;

/* ---------- time of day: colours by sun height (degrees) ---------- */
const LOOK = [
  { e: -14, zen: '#030819', mid: '#0a1939', hor: '#27507e', glow: '#3d6da0', key: '#9dbcff', ki: 1.55, sky: '#3f68b0', gnd: '#101a30', hi: 1.15, fog: '#142c50', star: 1, lamp: 1, ex: 1.12 },
  { e: -6, zen: '#0a1438', mid: '#2b346b', hor: '#b8676a', glow: '#f08a5c', key: '#a9b4ee', ki: 1.5, sky: '#5768ae', gnd: '#241f38', hi: 1.3, fog: '#3a3c68', star: .55, lamp: .95, ex: 1.08 },
  { e: 1, zen: '#213a74', mid: '#8d6e92', hor: '#f3a271', glow: '#ffc07a', key: '#ffc194', ki: 2, sky: '#8a86bd', gnd: '#4a3a48', hi: 1.35, fog: '#93788f', star: .08, lamp: .7, ex: 1 },
  { e: 9, zen: '#2b5b9b', mid: '#7fa3c8', hor: '#efd3b4', glow: '#ffe2ae', key: '#ffe0b4', ki: 2.5, sky: '#a6bfdf', gnd: '#5f5a5c', hi: 1.25, fog: '#a9b6c8', star: 0, lamp: .45, ex: .92 },
  { e: 30, zen: '#2465ae', mid: '#6ea8db', hor: '#cfe2ee', glow: '#fff3d6', key: '#fff3df', ki: 3, sky: '#b6d2ee', gnd: '#6a6a66', hi: 1.2, fog: '#b4cadb', star: 0, lamp: .35, ex: .86 }];
const CK = ['zen', 'mid', 'hor', 'glow', 'key', 'sky', 'gnd', 'fog'], NK = ['ki', 'hi', 'star', 'lamp', 'ex'];
LOOK.forEach(l => CK.forEach(k => l[k] = C(l[k])));
function lookAt(e) { let i = 0; while (i < LOOK.length - 2 && e > LOOK[i + 1].e) i++; const a = LOOK[i], b = LOOK[i + 1], t = clamp((e - a.e) / (b.e - a.e)), o = {};
  CK.forEach(k => o[k] = a[k].clone().lerp(b[k], t)); NK.forEach(k => o[k] = lerp(a[k], b[k], t)); return o; }
function sun(d) { // solar height for latitude 55 on the device's own clock
  const day = Math.floor((d - new Date(d.getFullYear(), 0, 0)) / 864e5), dec = -23.44 * cos(2 * PI * (day + 10) / 365) * PI / 180, lat = 55 * PI / 180;
  const summer = -d.getTimezoneOffset() > -new Date(d.getFullYear(), 0, 1).getTimezoneOffset() ? 1 : 0, h = d.getHours() + d.getMinutes() / 60 - summer, ha = (h - 12.2) * 15 * PI / 180;
  return { e: Math.asin(sin(lat) * sin(dec) + cos(lat) * cos(dec) * cos(ha)) * 180 / PI, ha }; }
const moonPhase = d => (((d / 864e5 + 2440587.5 - 2451550.1) / 29.530588853) % 1 + 1) % 1;
const seasonOf = d => { const m = d.getMonth(); return m === 11 || m < 2 ? 'winter' : m < 5 ? 'spring' : m < 8 ? 'summer' : 'autumn'; };
const SEASON = {
  winter: { snow: 1, leaf: null, fall: '#ffffff', size: .11, speed: 1.1, n: 1 },
  spring: { snow: .42, leaf: '#f2a9bd', fall: '#ffc9d6', size: .15, speed: .7, n: .45 },
  summer: { snow: .12, leaf: '#4f8a4c', fall: '#ffe08a', size: .1, speed: -.12, n: .22 },
  autumn: { snow: .2, leaf: '#c8452a', fall: '#e0692f', size: .17, speed: .8, n: .4 } };

/* ---------- small builders ---------- */
const paint = (g, fn) => { const p = g.attributes.position, n = g.attributes.normal, a = new Float32Array(p.count * 3), c = new THREE.Color();
  for (let i = 0; i < p.count; i++) { fn(c, p.getX(i), p.getY(i), p.getZ(i), n ? n.getY(i) : 0); a[i * 3] = c.r; a[i * 3 + 1] = c.g; a[i * 3 + 2] = c.b; } g.setAttribute('color', new THREE.BufferAttribute(a, 3)); return g; };
const solid = (g, hex) => { const k = C(hex); return paint(g, c => c.copy(k)); };
const at = (g, x, y, z, ry = 0, rz = 0) => { if (rz) g.rotateZ(rz); if (ry) g.rotateY(ry); g.translate(x, y, z); return g; };
const box = (w, h, d, hex, x, y, z, ry) => at(solid(new THREE.BoxGeometry(w, h, d), hex), x, y, z, ry);
const cyl = (r0, r1, h, hex, x, y, z, s = 12) => at(solid(new THREE.CylinderGeometry(r0, r1, h, s), hex), x, y, z);
const fuse = list => mergeGeometries(list.map(g => { const q = g.index ? g.toNonIndexed() : g; if (!q.attributes.uv) q.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(q.attributes.position.count * 2), 2)); return q; }));

function roofGeo(inner, outer, rise, lift, snow) { // sweeping hip roof with upturned corners
  const nu = 44, nv = 9, pos = [], col = [], idx = [], tile = C('#2b3340'), tile2 = C('#1c222c'), white = C('#eef4ff'), under = C('#7c2a20'), edge = C('#c04a30'), c = new THREE.Color();
  const pt = (s, v, side, drop) => { const w = pow(abs(s), 3.4), half = lerp(inner, outer, v) * (1 + .075 * w * v), x = s * half, z = half; let y = rise * pow(1 - v, 1.75) + lift * w * v * v - drop; if (!drop) y += .028 * cos(x * 17) * v; const a = side * PI / 2; return [x * cos(a) + z * sin(a), y, -x * sin(a) + z * cos(a)]; };
  for (let side = 0; side < 4; side++) for (const layer of [0, 1]) { const b = pos.length / 3;
    for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { const s = i / nu * 2 - 1, v = j / nv, p = pt(s, v, side, layer ? .13 : 0); pos.push(...p);
      if (layer) c.copy(j === nv ? edge : under); else { const n = fbm(p[0] * 1.7 + side * 5 + outer * 3, p[2] * 1.7 + 4, 3), k = snow * sstep(.2, .55, n + .32 * (1 - v)) ; c.copy(cos(s * lerp(inner, outer, v) * 17) > 0 ? tile : tile2).lerp(white, clamp(k * .95)); if (j === nv) c.lerp(edge, .55); }
      col.push(c.r, c.g, c.b); }
    for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = b + j * (nu + 1) + i, d = a + nu + 1; layer ? idx.push(a, a + 1, d, a + 1, d + 1, d) : idx.push(a, d, a + 1, a + 1, d, d + 1); }
    if (layer) for (let i = 0; i < nu; i++) { const lo = b + nv * (nu + 1) + i, hi = lo - (nv + 1) * (nu + 1); idx.push(hi, lo, hi + 1, hi + 1, lo, lo + 1); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx); g.computeVertexNormals(); return g; }

function wallTex(glow) { const c = document.createElement('canvas'); c.width = 512; c.height = 128; const x = c.getContext('2d');
  x.fillStyle = glow ? '#000' : '#5e1d16'; x.fillRect(0, 0, 512, 128);
  for (let i = 0; i < 5; i++) { const l = 14 + i * 100, w = 84, door = i === 2, g = x.createLinearGradient(0, 18, 0, 116);
    if (glow) { g.addColorStop(0, '#ffb765'); g.addColorStop(.6, '#ff9a3f'); g.addColorStop(1, '#c55a1c'); } else { g.addColorStop(0, '#f1d7a8'); g.addColorStop(1, '#d9ad72'); }
    x.fillStyle = g; x.fillRect(l, 20, w, door ? 100 : 78);
    x.strokeStyle = glow ? '#1a0500' : '#4a1712'; x.lineWidth = 4; for (let k = 0; k <= (door ? 2 : 5); k++) { x.beginPath(); x.moveTo(l + k * w / (door ? 2 : 5), 20); x.lineTo(l + k * w / (door ? 2 : 5), 120); x.stroke(); }
    for (let k = 0; k < 4; k++) { x.beginPath(); x.moveTo(l, 20 + k * 26); x.lineTo(l + w, 20 + k * 26); x.stroke(); } }
  if (!glow) { x.fillStyle = '#a8321f'; for (let i = 0; i <= 5; i++) x.fillRect(i * 100 - 2, 0, 16, 128); x.fillRect(0, 0, 512, 14); x.fillStyle = '#7d2317'; x.fillRect(0, 118, 512, 10); }
  else { x.fillStyle = '#000'; for (let i = 0; i <= 5; i++) x.fillRect(i * 100 - 2, 0, 16, 128); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }

/* ---------- glow points: every light in the world shares one draw call ---------- */
function Glows(maxN) { const g = new THREE.BufferGeometry(), P = new Float32Array(maxN * 3), K = new Float32Array(maxN * 3), S = new Float32Array(maxN);
  g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('k', new THREE.BufferAttribute(K, 3)); g.setAttribute('s', new THREE.BufferAttribute(S, 1));
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { px: { value: 1 } },
    vertexShader: `attribute vec3 k; attribute float s; varying vec3 vk; uniform float px; void main(){ vk=k; vec4 mv=modelViewMatrix*vec4(position,1.); mv.xyz*=1.-.45/max(1.,length(mv.xyz)); gl_Position=projectionMatrix*mv; gl_PointSize=min(420.,s*px*projectionMatrix[1][1]/max(.5,-mv.z)); }`,
    fragmentShader: `varying vec3 vk; void main(){ float d=length(gl_PointCoord-.5)*2.; if(d>1.)discard; float a=pow(1.-d,2.6)*.75+exp(-d*d*34.)*.9; gl_FragColor=vec4(vk*a,1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }` });
  const o = new THREE.Points(g, m); o.frustumCulled = false; o.renderOrder = 5; let n = 0;
  return { o, m, begin() { n = 0; }, add(p, c, i, s) { if (n >= maxN || i <= .004) return; P[n * 3] = p.x; P[n * 3 + 1] = p.y; P[n * 3 + 2] = p.z; K[n * 3] = c.r * i; K[n * 3 + 1] = c.g * i; K[n * 3 + 2] = c.b * i; S[n] = s; n++; },
    end() { g.setDrawRange(0, n); for (const a in g.attributes) g.attributes[a].needsUpdate = true; } }; }

/* ==================================================================== */
export function createWorld(canvas, opts = {}) {
  const phone = matchMedia('(max-width:700px)').matches, still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const nowD = () => opts.now ? opts.now() : new Date();
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.shadowMap.autoUpdate = false;
  let dpr = min(devicePixelRatio || 1, phone ? 1.75 : 1.6);
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(38, 1, .5, 900); scene.fog = new THREE.FogExp2('#142c50', .0135);
  const season = SEASON[opts.season || seasonOf(nowD())], amber = C('#ffa24a'), red = C('#ff4a26'), green = C('#5fe0a0');

  /* sky */
  const skyU = { zen: { value: C(0) }, mid: { value: C(0) }, hor: { value: C(0) }, glow: { value: C(0) }, sunD: { value: V3(0, 0, -1) }, moonD: { value: V3(-.135, .375, -1).normalize() }, star: { value: 1 }, aur: { value: 0 }, t: { value: 0 }, ph: { value: moonPhase(nowD().getTime()) } };
  const sky = new THREE.Mesh(new THREE.SphereGeometry(500, 48, 32), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: skyU,
    vertexShader: `varying vec3 d; void main(){ d=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `varying vec3 d; uniform vec3 zen,mid,hor,glow,sunD,moonD; uniform float star,aur,t,ph;
    float h3(vec3 p){ p=fract(p*.3183099+.1); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
    float h2(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
    float n2(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }
    float fb(vec2 p){ return n2(p)*.5+n2(p*2.1+3.)*.27+n2(p*4.3+7.)*.14+n2(p*8.7)*.08; }
    void main(){ vec3 v=normalize(d); float y=max(v.y,0.);
      vec3 c=mix(hor,mid,smoothstep(0.,.26,y)); c=mix(c,zen,smoothstep(.16,.8,y));
      float s=max(dot(v,sunD),0.); c+=glow*(pow(s,5.)*.28*(1.-y)+pow(s,60.)*.4); c+=glow*smoothstep(.9994,.9998,s)*4.*step(0.,sunD.y);
      vec3 q=v*165.; vec3 id=floor(q); float r=h3(id); vec3 f=fract(q)-.5; float tw=.65+.35*sin(t*(1.+r*3.)+r*90.);
      float st=step(.987,r)*smoothstep(.34,.0,length(f))*tw; float band=pow(max(0.,1.-abs(dot(v,normalize(vec3(.55,.42,.5))))*2.4),2.);
      c+=star*st*mix(vec3(.75,.86,1.),vec3(1.,.86,.7),fract(r*77.))*(1.1+band*1.6)*smoothstep(.02,.2,y);
      c+=star*band*fb(v.xz*5.+v.y*3.)*vec3(.12,.15,.24)*smoothstep(.05,.4,y);
      float cl=fb(v.xz/(v.y+.22)*1.25+vec2(t*.006,0.)); cl=smoothstep(.5,.82,cl)*smoothstep(.02,.22,y); c=mix(c,mix(hor,glow,.25)*.9,cl*.34);
      vec3 mu=normalize(cross(vec3(0,1,0),moonD)), mv=cross(moonD,mu); vec2 m=vec2(dot(v,mu),dot(v,mv))/.027; float ml=length(m);
      if(dot(v,moonD)>0.){ float nightK=smoothstep(.0,.5,star); float disc=smoothstep(1.,.95,ml); float z=sqrt(max(0.,1.-ml*ml)); float a=ph*6.28318; vec3 L=vec3(sin(a),0.,-cos(a)); float lit=smoothstep(-.06,.12,dot(vec3(m,z),L));
        float mar=.42+.95*smoothstep(.25,.75,fb(m*1.5+4.)); c=mix(c,vec3(1.,.96,.88)*mar*(lit*.95+.03),disc*max(nightK,.3*lit)); float full=.5-.5*cos(a); c+=nightK*(.25+.75*full)*vec3(.45,.6,.95)*(exp(-ml*.42)*.34+exp(-ml*.09)*.09)*(1.-disc); }
      if(aur>.004){ vec2 p=v.xz/(v.y+.28); float A=0.; vec3 ac=vec3(0.); for(int i=0;i<9;i++){ float k=float(i)/8.; vec2 u=v.xz/(v.y+.18+k*.2)*1.5; float w=n2(vec2(u.x*1.3+t*.03,u.y*.6))*2.2; float cu=1.-abs(sin(u.y*1.7+w+u.x*.55+t*.045)); cu=pow(cu,7.)*(.45+.75*n2(vec2(u.x*9.+t*.25,k))); ac+=cu*mix(vec3(.12,.95,.55),vec3(.5,.25,.95),smoothstep(.25,1.,k))*(1.-k*.65); }
        c+=ac*.17*aur*smoothstep(.06,.26,v.y)*smoothstep(1.02,.5,v.y)*(.25+.75*star); }
      if(v.y<0.) c=mix(hor,mid,.25);
      c+=(h2(gl_FragCoord.xy)-.5)*.006;
      gl_FragColor=vec4(c,1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }` })); sky.renderOrder = -10; sky.frustumCulled = false; scene.add(sky);

  /* light */
  const key = new THREE.DirectionalLight('#fff', 1); key.castShadow = true; key.shadow.mapSize.setScalar(phone ? 1024 : 2048); Object.assign(key.shadow.camera, { left: -34, right: 34, top: 34, bottom: -20, near: 10, far: 150 }); key.shadow.bias = -.0012; key.shadow.normalBias = .12; scene.add(key, key.target);
  const hemi = new THREE.HemisphereLight('#fff', '#000', 1); scene.add(hemi);
  const lampTop = new THREE.PointLight('#ff9a45', 0, 26, 1.6); lampTop.position.set(3.9, TOP + 3.4, PZ + 6.4); scene.add(lampTop);
  const lampGate = new THREE.PointLight('#ff4524', 0, 22, 1.7); lampGate.position.set(3, 3.4, 31.6); scene.add(lampGate);
  const lampYou = new THREE.PointLight('#ffb35e', 0, 13, 1.7); scene.add(lampYou);

  /* terrain */
  { const n = phone ? 190 : 250, g = new THREE.PlaneGeometry(2, 2, n, n); g.rotateX(-PI / 2); const p = g.attributes.position, R = 118, w = u => Math.sign(u) * (abs(u) * .34 + .66 * pow(abs(u), 2.4)) * R;
    for (let i = 0; i < p.count; i++) { const x = w(p.getX(i)), z = w(p.getZ(i)) - 6; p.setXYZ(i, x, height(x, z), z); }
    g.computeVertexNormals(); const rock = C('#39404d'), rock2 = C('#23272f'), snow = C('#e9f1ff'), moss = C(season.snow > .9 ? '#5b6675' : season.snow > .3 ? '#5d7a4d' : season === SEASON.autumn ? '#7a6a3f' : '#456b3d'), dirt = C('#6d655d');
    paint(g, (c, x, y, z, ny) => { const f = fbm(x * .5, z * .5, 4), line = lerp(24, -4, season.snow); c.copy(rock2).lerp(rock, f * 1.4); c.lerp(moss, sstep(.62, .85, ny + f * .2) * .95); const s = sstep(.55, .8, ny + (f - .5) * .35) * sstep(line - 3, line + 4, y + f * 5); c.lerp(snow, s); if (y < 1) c.lerp(rock2, sstep(.7, -.4, y) * .8);
      const d = nearPath(x, z)[0]; if (d < 1.3) c.lerp(dirt, sstep(1.2, .5, d) * (1 - season.snow * .72)); });
    const tm = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .94, metalness: 0 });
    tm.onBeforeCompile = sh => { sh.uniforms.snowK = { value: season.snow };
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 wP; varying vec3 wN;').replace('#include <begin_vertex>', '#include <begin_vertex>\nwP=position; wN=normal;');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
        varying vec3 wP; varying vec3 wN; uniform float snowK; float hh(vec3 p){ p=fract(p*.3183099+vec3(.1,.2,.3)); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
        float vn(vec3 p){ vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(mix(hh(i),hh(i+vec3(1,0,0)),f.x),mix(hh(i+vec3(0,1,0)),hh(i+vec3(1,1,0)),f.x),f.y),mix(mix(hh(i+vec3(0,0,1)),hh(i+vec3(1,0,1)),f.x),mix(hh(i+vec3(0,1,1)),hh(i+vec3(1,1,1)),f.x),f.y),f.z); }
        float rk(vec3 p){ return vn(p*vec3(1.1,2.6,1.1))*.5+vn(p*vec3(2.7,5.5,2.7)+4.)*.3+vn(p*vec3(6.5,11.,6.5)+9.)*.2; }`)
      .replace('#include <color_fragment>', `#include <color_fragment>
        float fa=smoothstep(90.,30.,length(cameraPosition-wP)); float r0=rk(wP); float up=normalize(wN).y; float lum=dot(diffuseColor.rgb,vec3(.33));
        vec3 rock=mix(vec3(.018,.023,.034),vec3(.098,.112,.142),smoothstep(.25,.75,r0)); float sn=smoothstep(.0,.16,lum*1.15+(r0-.5)*.5*fa-.2+ (up-.72)*.5);
        diffuseColor.rgb=mix(mix(rock,diffuseColor.rgb,.35),diffuseColor.rgb*(.9+.16*r0),mix(1.,sn,step(.3,snowK)));`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        { float ro=1.-.78*sn; vec3 q=wP; float e=.07; vec3 gr=vec3(rk(q+vec3(e,0,0))-r0,rk(q+vec3(0,e,0))-r0,rk(q+vec3(0,0,e))-r0)/e; vec3 gv=(viewMatrix*vec4(gr,0.)).xyz; gv-=normal*dot(gv,normal); normal=normalize(normal-gv*.62*ro*fa); }`); };
    const m = new THREE.Mesh(g, tm); m.receiveShadow = m.castShadow = true; scene.add(m); }
  /* far ranges */
  [[150, 34, 0], [210, 58, 40], [285, 88, 90]].forEach(([r, h, o], k) => { const n = 900, pos = [], idx = [], nor = []; for (let i = 0; i <= n; i++) { const a = i / n * PI * 1.5 - PI * 1.25, x = cos(a) * r, z = sin(a) * r, y = 4 + (ridged(i * .017 + o, k * 7 + 2, 7) - .12) * h * (.62 + .5 * fbm(i * .008 + o, 3.3, 3)); pos.push(x, -6, z, x, y, z); const nn = V3(-cos(a), .8, -sin(a)).normalize(); nor.push(nn.x, nn.y, nn.z, nn.x, nn.y, nn.z); if (i < n) { const b = i * 2; idx.push(b, b + 2, b + 1, b + 1, b + 2, b + 3); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setIndex(idx); const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { hor: skyU.hor, mid: skyU.mid, zen: skyU.zen, fogc: { value: C(0) }, k: { value: k / 2 }, top: { value: h } },
      vertexShader: `varying vec3 w; void main(){ w=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
      fragmentShader: `varying vec3 w; uniform vec3 hor,mid,zen,fogc; uniform float k,top; float h2(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); } float n2(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }
      void main(){ float y=clamp(w.y/top,0.,1.); float a=atan(w.x,-w.z)*(95.+k*60.); float st=n2(vec2(a+w.y*.45,w.y*.1))*.45+n2(vec2(a*2.3-w.y*.6,w.y*.24))*.33+n2(vec2(a*5.+w.y*.9,w.y*.6))*.22; float s=smoothstep(.36,.66,st+y*.24-.06);
      vec3 c=mix(zen*1.1,mid,.2+k*.3); c=mix(c,mix(hor,vec3(.75,.85,1.)*(.25+length(hor)*.6),.45),s*(.27-k*.08)); c=mix(c,mix(hor,mid,.6),.1+k*.34); c=mix(mix(fogc,hor,.4),c,smoothstep(.0,.6,y)); gl_FragColor=vec4(c,1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      }` })); m.userData.far = 1; m.renderOrder = -5 - k; scene.add(m); });

  /* water */
  const water = new Reflector(new THREE.PlaneGeometry(420, 420), { textureWidth: 512, textureHeight: 512, clipBias: .003, multisample: phone ? 0 : 4, shader: { name: 'lake', uniforms: { color: { value: null }, tDiffuse: { value: null }, textureMatrix: { value: null }, t: { value: 0 }, deep: { value: C('#04101f') }, fogc: { value: C(0) }, eye: { value: V3(0, 0, 0) }, dens: { value: .0135 }, moonD: skyU.moonD, star: skyU.star },
    vertexShader: `uniform mat4 textureMatrix; varying vec4 u; varying vec3 w; void main(){ u=textureMatrix*vec4(position,1.); w=(modelMatrix*vec4(position,1.)).xyz; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform sampler2D tDiffuse; uniform float t,dens,star; uniform vec3 deep,fogc,eye,moonD; varying vec4 u; varying vec3 w;
    float h2(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); } float n2(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }
    float H(vec2 p){ return n2(p*vec2(.55,1.3)+vec2(t*.22,t*.12))*.6+n2(p*vec2(1.6,3.1)-vec2(t*.3,-t*.22))*.28+n2(p*vec2(4.,7.)+t*.4)*.09; }
    void main(){ vec3 V=eye-w; float D=length(V); V/=D; float e=.08; float a=H(w.xz); vec2 g=vec2(H(w.xz+vec2(e,0.))-a,H(w.xz+vec2(0.,e))-a)/e; float calm=1./(1.+D*.022);
      vec2 o=u.xy/u.w; o+=g*vec2(.006,.019)*calm; vec3 r=texture2D(tDiffuse,o).rgb; r=r*.6+(texture2D(tDiffuse,o+vec2(0.,.007)).rgb+texture2D(tDiffuse,o-vec2(0.,.007)).rgb)*.2;
      vec3 N=normalize(vec3(-g.x*.22,1.,-g.y*.22)); float fr=.12+.88*pow(1.-max(dot(N,V),0.),2.6); vec3 c=mix(deep+fogc*.07,r*.93,clamp(fr*.8+.3,0.,1.));
      vec3 h=normalize(V+moonD); c+=vec3(.75,.85,1.)*pow(max(dot(normalize(vec3(-g.x*.5,1.,-g.y*.5)),h),0.),700.)*.38*star*calm;
      float f=1.-exp(-dens*dens*1.7*D*D); c=mix(c,fogc,f*.9); gl_FragColor=vec4(c,1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }` } }); water.rotateX(-PI / 2); water.position.y = 0; scene.add(water); const WU = water.material.uniforms;

  /* pines and seasonal trees */
  const tmp = new THREE.Object3D(), trees = [];
  { const parts = [cyl(.05, .09, .7, '#2b211c', 0, .3, 0, 5)]; for (let k = 0; k < 7; k++) { const r = .84 - k * .107, h = .72 - k * .045, g = new THREE.ConeGeometry(r, h, 14, 1, true); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const a = Math.atan2(p.getZ(i), p.getX(i)), q = 1 + .24 * sin(a * 7 + k * 2.4); if (p.getY(i) < 0) p.setY(i, p.getY(i) - .1 * sin(a * 7 + k * 2.4)); p.setX(i, p.getX(i) * q); p.setZ(i, p.getZ(i) * q); } g.translate(0, .66 + k * .36, 0); g.computeVertexNormals();
      paint(g, (c, x, y, z, ny) => { c.set('#16302c').lerp(C('#234a3d'), rnd() * .7); if (ny > -.2) c.lerp(C('#e6efff'), season.snow * (.35 + .5 * rnd()) * sstep(r * 1.3, r * .2, hypot(x, z) * .9)); }); parts.push(g); }
    const g = fuse(parts), spots = []; let tries = 0, want = phone ? 520 : 900; while (spots.length < want && tries++ < 14000) { const a = rnd() * PI * 2, r = 7 + pow(rnd(), .8) * 62, x = cos(a) * r, z = sin(a) * r - 2, y = height(x, z); if (y < .7 || y > 25) continue; const s = hypot(height(x + .5, z) - y, height(x, z + .5) - y) / .5; if (s > 1.25 || nearPath(x, z)[0] < 1.7 || fbm(x * .11 + 4, z * .11, 3) < .42 || hypot(x - PX, z - PZ) < 8 || (z > 0 && abs(x - 2) < 8 && z < 13 && y > 14)) continue; spots.push([x, y, z]); }
    const m = new THREE.InstancedMesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1, flatShading: true }), spots.length); spots.forEach(([x, y, z], i) => { const s = .62 + rnd() * .75; tmp.position.set(x, y - .12, z); tmp.rotation.set(0, rnd() * 7, 0); tmp.scale.set(s, s * (1 + rnd() * .4), s); tmp.updateMatrix(); m.setMatrixAt(i, tmp.matrix); }); m.castShadow = true; m.receiveShadow = true; scene.add(m); trees.push(m);
    if (season.leaf) { const ps = [cyl(.05, .1, 1.1, '#2e2320', 0, .5, 0, 6)]; for (let k = 0; k < 7; k++) { const b = new THREE.IcosahedronGeometry(.42 + rnd() * .22, 1); b.translate((rnd() - .5) * 1.1, 1.25 + rnd() * .7, (rnd() - .5) * 1.1); paint(b, c => c.set(season.leaf).offsetHSL((rnd() - .5) * .03, 0, (rnd() - .5) * .12)); ps.push(b); }
      const lg = fuse(ps), n = 46, lm = new THREE.InstancedMesh(lg, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1, flatShading: true }), n); for (let i = 0; i < n; i++) { const p = pathAt((i + .5) / n * .86), sd = i % 2 ? 1 : -1, x = p.x + sd * (1.8 + rnd()), z = p.z + (rnd() - .5) * 1.4, s = .8 + rnd() * .5; tmp.position.set(x, height(x, z) - .1, z); tmp.rotation.set(0, rnd() * 7, 0); tmp.scale.setScalar(s); tmp.updateMatrix(); lm.setMatrixAt(i, tmp.matrix); } lm.castShadow = true; scene.add(lm); } }

  /* stone steps */
  { const n = 190, m = new THREE.InstancedMesh(new THREE.BoxGeometry(1.25, .16, .3), new THREE.MeshStandardMaterial({ color: C('#8a8f9c').lerp(C('#dfe8f8'), season.snow * .55), roughness: .95 }), n); for (let i = 0; i < n; i++) { const t = i / (n - 1) * .972, p = pathAt(t), q = pathAt(min(1, t + .004)), o = pathAt(max(0, t - .004)); tmp.position.copy(p); tmp.position.y += .02; tmp.rotation.set(0, Math.atan2(q.x - o.x, q.z - o.z) + (rnd() - .5) * .08, 0); tmp.scale.set(.92 + rnd() * .16, 1, 1); tmp.updateMatrix(); m.setMatrixAt(i, tmp.matrix); } m.receiveShadow = m.castShadow = true; scene.add(m); }

  /* pagoda */
  const ROT = -.34, pagoda = new THREE.Group(); pagoda.position.set(PX, TOP - .1, PZ); pagoda.rotation.y = ROT; scene.add(pagoda);
  const wallM = new THREE.MeshStandardMaterial({ map: wallTex(false), emissiveMap: wallTex(true), emissive: '#ffffff', emissiveIntensity: 1, roughness: .75 }), eaves = [];
  { const st = [], walls = []; st.push(box(6.9, .5, 6.9, '#777d89', 0, .2, 0), box(6.2, .45, 6.2, '#8b919c', 0, .62, 0)); for (let i = 0; i < 4; i++) st.push(box(1.7, .16, .32, '#9aa0ab', 0, .1 + i * .19, 4.1 - i * .27));
    let y = .84; for (let i = 0; i < 5; i++) { const half = 1.95 - i * .24, h = 1.28 - i * .07, out = half + 1.32 - i * .07, rise = i === 4 ? 1.5 : .78;
      const w = new THREE.BoxGeometry(half * 2, h, half * 2); at(w, 0, y + h / 2, 0); walls.push(w);
      for (let q = 0; q < 4; q++) for (const s of [-1, -.5, 0, .5, 1]) { const g = cyl(.075, .085, h, '#c23b24', s * half, y + h / 2, half + .03, 8); g.rotateY(q * PI / 2); st.push(g); }
      if (i) for (let q = 0; q < 4; q++) { const L = half + .34; for (const yy of [.34, .2]) { const g = box(L * 2, .045, .045, '#d04a2f', 0, y + yy, L); g.rotateY(q * PI / 2); st.push(g); } for (let k = 0; k <= 8; k++) { const g = box(.045, .36, .045, '#b83a24', (k / 4 - 1) * L, y + .18, L); g.rotateY(q * PI / 2); st.push(g); } const f = box(L * 2 + .1, .07, .5, '#5a241b', 0, y, L - .2); f.rotateY(q * PI / 2); st.push(f); }
      for (let q = 0; q < 4; q++) for (let k = 0; k < 9; k++) { const g = box(.09, .09, .95, '#8c2c1d', (k / 4 - 1) * half * 1.12, y + h - .06, half + .42); g.rotateY(q * PI / 2); st.push(g); }
      const rg = roofGeo(i === 4 ? .1 : half * .86, out, rise, .52, season.snow); rg.translate(0, y + h - .02, 0); st.push(rg); eaves.push({ y: y + h - .02, out }); y += h + (i === 4 ? rise : .6); }
    st.push(cyl(.28, .36, .3, '#c79a4a', 0, y, 0)); st.push(cyl(.045, .07, 3, '#c79a4a', 0, y + 1.5, 0, 8)); for (let k = 0; k < 7; k++) { const g = new THREE.TorusGeometry(.33 - k * .028, .035, 6, 20); g.rotateX(PI / 2); st.push(at(solid(g, '#d9ac58'), 0, y + .55 + k * .27, 0)); } st.push(at(solid(new THREE.SphereGeometry(.14, 12, 10), '#ffd98a'), 0, y + 3.05, 0)); pagoda.userData.tip = y + 3.05;
    const a = new THREE.Mesh(fuse(st), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .72, side: THREE.DoubleSide })); a.castShadow = a.receiveShadow = true; const b = new THREE.Mesh(fuse(walls), wallM); b.receiveShadow = true; pagoda.add(a, b); pagoda.updateMatrixWorld(true); }

  /* gate in the water */
  const gate = new THREE.Group(); gate.position.set(3, -.3, 31); scene.add(gate); const gateM = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .6, emissive: '#ff2a10', emissiveIntensity: 0 });
  { const st = [], beam = (w, h, d, y, lift, hex) => { const g = new THREE.BoxGeometry(w, h, d, 24, 1, 1), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const s = p.getX(i) / (w / 2); p.setY(i, p.getY(i) + lift * abs(s) ** 2.6); if (abs(s) > .99) p.setX(i, p.getX(i) + Math.sign(s) * p.getY(i) * .35); } g.computeVertexNormals(); return at(solid(g, hex), 0, y, 0); };
    for (const s of [-1, 1]) { const g = cyl(.27, .35, 6.4, '#d23f24', 0, 0, 0, 18); g.rotateZ(s * .045); g.translate(s * 2.35, 3.1, 0); st.push(g, cyl(.46, .5, .8, '#1d1f26', s * 2.5, .3, 0, 18)); for (const z of [-1, 1]) st.push(cyl(.14, .17, 2.7, '#c23a22', s * 2.5, 1.2, z * 1.05, 10)); st.push(box(.16, .18, 2.7, '#c23a22', s * 2.45, 1.9, 0)); }
    st.push(box(5.9, .34, .26, '#d23f24', 0, 4.7, 0), box(.36, .85, .24, '#2a2024', 0, 5.35, 0), beam(7, .38, .5, 5.95, .3, '#d8452a'), beam(7.7, .22, .74, 6.25, .36, '#1b1d24')); if (season.snow > .3) st.push(beam(7.5, .1, .66, 6.41, .36, '#eef4ff'));
    const m = new THREE.Mesh(fuse(st), gateM); m.castShadow = true; gate.add(m); }

  /* milestone stones, habit lanterns, task lanterns */
  const toroG = fuse([box(.5, .14, .5, '#8d93a0', 0, .07, 0), cyl(.12, .16, .62, '#9aa0ad', 0, .42, 0, 8), box(.46, .1, .46, '#8d93a0', 0, .76, 0), box(.09, .34, .09, '#8d93a0', -.15, .98, -.15), box(.09, .34, .09, '#8d93a0', .15, .98, -.15), box(.09, .34, .09, '#8d93a0', -.15, .98, .15), box(.09, .34, .09, '#8d93a0', .15, .98, .15), at(paint(new THREE.ConeGeometry(.5, .34, 4, 1).rotateY(PI / 4), (c, x, y) => c.set(season.snow > .5 ? '#e6eefc' : '#8d93a0')), 0, 1.32, 0), box(.72, .07, .72, '#878d99', 0, 1.14, 0), cyl(.05, .07, .16, '#9aa0ad', 0, 1.53, 0, 8)]);
  const toroM = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .9, side: THREE.DoubleSide }), wickG = new THREE.BoxGeometry(.24, .3, .24); wickG.translate(0, .98, 0);
  const pearG = (() => { const p = []; for (let i = 0; i <= 10; i++) { const v = i / 10; p.push(new THREE.Vector2(.07 + .15 * pow(sin(PI * (v * .86 + .07)), .7), -.42 * v)); } const g = new THREE.LatheGeometry(p, 16); return paint(g, (c, x, y) => { const v = clamp(-y / .42), e = v < .08 || v > .92 ? .12 : (.62 + .38 * sin(PI * v)) * (.84 + .16 * cos(v * 44)); c.setRGB(e, e * e, e * e * e); }); })();
  const boatG = new THREE.CylinderGeometry(.36, .28, .72, 4, 1); boatG.rotateY(PI / 4); boatG.translate(0, .5, 0); paint(boatG, (c, x, y) => { const e = .34 + .66 * sstep(.95, .2, y); c.setRGB(e, e * e, e * e); }); const raftG = fuse([box(.78, .08, .78, '#3a2820', 0, .07, 0), box(.62, .05, .62, '#4b342a', 0, .87, 0)]);
  const gM = new THREE.Group(), gH = new THREE.Group(), gT = new THREE.Group(); scene.add(gM, gH, gT);
  let sparks = [], shells = [], miles = [], habits = [], tasks = [], rising = [], pulses = [], state = { ready: false, habitPct: 0, waiting: 0, prog: 0 };
  const you = V3(0, 0, 0), youT = { v: 0, to: 0 };

  function setMiles(list) { const sig = list.map(m => m.id).join(); if (sig !== gM.userData.sig) { gM.userData.sig = sig; gM.clear(); miles = list.map((m, i) => { const t = lerp(.1, .93, list.length < 2 ? .5 : i / (list.length - 1)), p = pathAt(t), q = pathAt(min(1, t + .01)), o = pathAt(t - .01), dir = V3(q.x - o.x, 0, q.z - o.z).normalize(), sd = p.x > 0 ? 1 : -1; const nx = dir.z, nz = -dir.x, k = (nz > 0 ? 1 : -1); p.x += nx * k * .95; p.z += nz * k * .95; const g = new THREE.Group(); g.position.copy(p); g.scale.setScalar(1.12); const w = new THREE.Mesh(wickG, new THREE.MeshBasicMaterial({ color: '#000' })); const b = new THREE.Mesh(toroG, toroM); b.castShadow = true; g.add(b, w); gM.add(g); return { t, g, w, pos: p.clone().add(V3(0, 1.1, 0)), lit: 0 }; }); }
    list.forEach((m, i) => Object.assign(miles[i], { d: m, to: m.done ? 1 : m.blocked ? .04 : .28 }));
    let k = list.findIndex(m => !m.done), pr; if (!list.length) pr = 0; else if (k < 0) pr = 1; else { const a = k ? miles[k - 1].t : .02; pr = lerp(a, miles[k].t, clamp(list[k].p)); } youT.to = pr; }
  function setHabits(list) { const sig = list.map(m => m.id).join(); if (sig !== gH.userData.sig) { gH.userData.sig = sig; gH.clear(); const N = list.length, cap = eaves.map(e => e.out), tot = cap.reduce((a, b) => a + b, 0); let left = N; const cnt = cap.map((c, i) => { const k = i === 4 ? left : min(left, Math.round(N * c / tot)); left -= k; return k; }); let idx = 0; habits = [];
      cnt.forEach((k, i) => { const e = eaves[i], R = e.out * .97; for (let j = 0; j < k; j++) { const u = (j + .5) / k * 2, onX = u >= 1, s = onX ? u - 1 : u, a = onX ? V3(R, 0, lerp(R, -R, s)) : V3(lerp(-R, R, s), 0, R), w = pow(abs(s * 2 - 1), 3.4); a.y = e.y + .52 * w - .2; const p = pagoda.localToWorld(a.clone()); const m = new THREE.Mesh(pearG, new THREE.MeshBasicMaterial({ color: '#000', vertexColors: true })); m.position.copy(p); gH.add(m); habits.push({ d: list[idx], m, pos: p.clone().add(V3(0, -.2, 0)), lit: 0, ph: idx * 1.7 }); idx++; } }); }
    list.forEach((h, i) => { const o = habits[i]; if (!o) return; if (state.ready && h.on && !o.d.on) pulses.push({ p: o.pos, t: 0, c: amber }); o.d = h; }); }
  const TS = [[-3.5, 40], [6.8, 42], [1.4, 45.5], [-8.6, 43.5], [10.8, 38.5], [-1.2, 36.5], [-6.4, 48], [5.2, 49], [-12.5, 38.5], [14, 44], [9.6, 48.5], [-11, 49]], PC = { Urgent: '#ff3d1c', High: '#ff9420', Medium: '#ffb873', Low: '#5f9dff', Backlog: '#5f9dff' };
  function setTasks(list) { const keep = new Set(list.map(t => t.id)); const gone = tasks.filter(t => !keep.has(t.d.id)); gone.forEach(t => { if (state.ready && !still) { rising.push({ ...t, k: 0, from: t.g.position.clone() }); } else gT.remove(t.g); }); tasks = tasks.filter(t => keep.has(t.d.id));
    list.slice(0, TS.length).forEach(d => { let o = tasks.find(t => t.d.id === d.id); if (!o) { const used = new Set(tasks.map(t => t.slot)); let s = 0; while (used.has(s)) s++; const g = new THREE.Group(), mat = new THREE.MeshBasicMaterial({ color: '#fff', transparent: true, vertexColors: true }); const b = new THREE.Mesh(boatG, mat); g.add(b, new THREE.Mesh(raftG, toroM)); g.position.set(TS[s][0], 0, TS[s][1]); g.rotation.y = s * 1.3; g.scale.setScalar(1.15); gT.add(g); o = { g, mat, slot: s, ph: s * 2.1, lit: 0 }; tasks.push(o); } o.d = d; o.c = C(PC[d.prio] || PC.Medium); }); }

  let cele = 0;
  function celebrate() { const cs = ['#ffb347', '#ff5a36', '#6fd6ff', '#7dffb0', '#c79bff']; for (let i = 0; i < 6; i++) shells.push({ x: [-9, 8, -2, 13, -14, 3][i] + rnd() * 2, y: TOP + 9 + rnd() * 6, z: PZ - 7 - rnd() * 5, t: -.5 - i * .5, c: C(cs[i % 5]) }); cele = 7; dirty(8000); }
  const glows = Glows(620); scene.add(glows.o);
  /* falling snow, petals, leaves, or fireflies */
  const fN = floor((phone ? 700 : 1500) * season.n), fall = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(Float32Array.from({ length: fN * 3 }, () => rnd()), 3)), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { t: { value: 0 }, px: { value: 1 }, c: { value: C(season.fall) }, eye: { value: V3(0, 0, 0) }, sp: { value: season.speed }, sz: { value: season.size }, dim: { value: 1 } },
    vertexShader: `uniform float t,px,sp,sz; uniform vec3 eye; varying float a; void main(){ vec3 B=vec3(46.,30.,46.); vec3 p=position*B; float s=fract(position.x*91.7); p.y-=t*sp*(.6+s*.8); p.x+=sin(t*.5+s*40.)*1.1+t*.25; p.z+=cos(t*.37+s*60.)*.9; p=mod(p-eye+B*.5,B)-B*.5+eye; vec4 mv=viewMatrix*vec4(p,1.); float d=length(p-eye); a=smoothstep(1.,4.,d)*smoothstep(23.,12.,d)*(.45+.55*s); gl_Position=projectionMatrix*mv; gl_PointSize=sz*(.6+s*.8)*px*projectionMatrix[1][1]/max(.5,-mv.z); if(p.y<.05) a=0.; }`,
    fragmentShader: `uniform vec3 c; uniform float dim; varying float a; void main(){ float d=length(gl_PointCoord-.5)*2.; gl_FragColor=vec4(c*dim,a*smoothstep(1.,.15,d)*.85);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }` })); fall.frustumCulled = false; fall.renderOrder = 6; scene.add(fall);

  /* ---------- camera: one shot per section ---------- */
  const WIDE = [ // pos, target, fov, shiftX, shiftY (share of the screen the subject moves away from the text)
    { p: [-8, 4.6, 72], a: [0, 12.4, 0], f: 37, x: .16, y: 0 }, { p: [10.6, 24.6, 20], a: [0, 27.6, -1.5], f: 36, x: .17, y: 0 }, { p: [-3, 3.5, 60], a: [1, 3.4, 30], f: 34, x: .16, y: 0 },
    { p: [11, 2, 45], a: [2.6, 4.7, 27], f: 38, x: .16, y: 0 }, { p: [-13, 13.5, 47], a: [.5, 13.6, 7], f: 38, x: .17, y: 0 }, { p: [-1, 9, 52], a: [0, 28, -4], f: 48, x: 0, y: -.2 }];
  const TALL = [{ p: [-6, 7, 92], a: [.5, 13, 0], f: 46, x: 0, y: -.055 }, { p: [13.5, 23.4, 27.5], a: [0, 28.2, -1.5], f: 46, x: 0, y: .235 }, { p: [2, 11, 79], a: [1.4, 1.6, 41], f: 42, x: 0, y: .235 }, { p: [9, 2.6, 57], a: [3, 5, 27], f: 44, x: 0, y: .23 }, { p: [-10, 14, 60], a: [.5, 14.2, 7], f: 44, x: 0, y: .2 }, { p: [-1, 9, 58], a: [0, 27, -4], f: 58, x: 0, y: -.1 }];
  let W = 1, H = 1, tall = false, st = 0, stS = 0, yaw = 0, yawS = 0, pitch = 0, pitchS = 0, mx = 0, my = 0, mxS = 0, myS = 0, intro = 0, introT = 0;
  const cp = V3(0, 0, 0), ca = V3(0, 0, 0), q1 = V3(0, 0, 0);
  const shot = s => { const L = tall ? TALL : WIDE, i = clamp(floor(s), 0, L.length - 1), j = min(L.length - 1, i + 1), f = s - i, t = f * f * (3 - 2 * f), a = L[i], b = L[j]; cp.set(...a.p).lerp(q1.set(...b.p), t); const arc = sin(PI * t); cp.y += arc * (i === 1 ? 2.5 : 1.2); cp.z += arc * (i === 0 ? 0 : 2); ca.set(...a.a).lerp(q1.set(...b.a), t); return { f: lerp(a.f, b.f, t), x: lerp(a.x, b.x, t), y: lerp(a.y, b.y, t) }; };
  function resize(soft) { const w0 = canvas.clientWidth || innerWidth, h0 = canvas.clientHeight || innerHeight; if (soft && w0 === W && h0 === H) return; W = w0; H = h0; tall = W < 900 && W / H < 1.05; skyU.moonD.value.set(tall ? .262 : -.135, tall ? .385 : .375, -1).normalize(); renderer.setPixelRatio(dpr); renderer.setSize(W, H, false); const r = W * dpr, k = phone ? .5 : .6; water.getRenderTarget().setSize(floor(r * k), floor(H * dpr * k)); cam.aspect = W / H; glows.m.uniforms.px.value = fall.material.uniforms.px.value = H * dpr / 2; dirty(); }

  /* ---------- time ---------- */
  let look = lookAt(-20), clockAt = 0;
  function setClock() { const d = nowD(), s = sun(d); look = lookAt(s.e); const L = look; skyU.zen.value.copy(L.zen); skyU.mid.value.copy(L.mid); skyU.hor.value.copy(L.hor); skyU.glow.value.copy(L.glow); skyU.star.value = L.star; skyU.ph.value = moonPhase(d.getTime());
    const side = clamp(s.ha / 1.7, -1, 1); skyU.sunD.value.set(-side * 1.15, sin(max(s.e, -9) * PI / 180), -1 + .15 * abs(side)).normalize(); key.color.copy(L.key); key.intensity = L.ki; const day = sstep(-3, 5, s.e);
    key.position.set(lerp(-34, -side * 46, day), lerp(48, 16 + max(0, s.e) * .9, day), lerp(34, 36, day)); key.target.position.set(0, 8, 4); key.target.updateMatrixWorld(); hemi.color.copy(L.sky); hemi.groundColor.copy(L.gnd); hemi.intensity = L.hi; scene.fog.color.copy(L.fog); scene.fog.density = WU.dens.value = lerp(.0135, .0088, day); WU.fogc.value.copy(L.fog); WU.deep.value.copy(L.zen).multiplyScalar(.45); scene.traverse(o => { if (o.userData.far) o.material.uniforms.fogc.value.copy(L.fog); }); renderer.toneMappingExposure = L.ex; fall.material.uniforms.dim.value = lerp(.95, .62, L.star); renderer.shadowMap.needsUpdate = true; opts.onDay && opts.onDay(sstep(-7, 4, s.e)); clockAt = performance.now(); }

  /* ---------- frame ---------- */
  let raf = 0, last = 0, T = 0, on = false, busyTill = 0, slow = 0, frames = 0, hover = null; const dirty = (ms = 900) => { busyTill = max(busyTill, performance.now() + ms); };
  const col = new THREE.Color(), hot = C('#ffd59a');
  function frame(now) { if (!on) return; raf = requestAnimationFrame(frame); const active = now < busyTill || shells.length || sparks.length || rising.length || pulses.length || introT < 1 || abs(st - stS) > .002; if (!active && now - last < (phone ? 40 : 30)) return; let dt = min(.06, (now - last) / 1000 || .016); step(dt, now);
    const cost = now - last; last = now; if (active && cost < 400) { frames++; slow += cost > 26 ? 1 : 0; if (frames >= 50) { if (slow > 30 && dpr > .85) { dpr = max(.85, dpr * .82); resize(); } frames = slow = 0; } } }
  function step(dt, now = performance.now()) { T += still ? 0 : dt; if (now - clockAt > 60000) setClock();
    const e = r => 1 - Math.exp(-dt * r); const k = still ? 1 : e(3.6); stS += (st - stS) * k; yawS += (yaw - yawS) * e(6); pitchS += (pitch - pitchS) * e(6); mxS += (mx - mxS) * e(2.5); myS += (my - myS) * e(2.5); if (!dragging) { yaw *= Math.exp(-dt * .55); pitch *= Math.exp(-dt * .9); }
    if (introT < 1) introT = min(1, introT + dt / 4.2); intro = 1 - (1 - pow(1 - introT, 3)); const s = shot(stS);
    if (cele > 0) { cele -= dt; const k = sstep(0, 1.6, cele) * sstep(7, 5.6, cele); ca.y = lerp(ca.y, max(ca.y, 21), k); cp.y += 1.5 * k; cp.z += 12 * k; } // look up for the fireworks
    if (intro > 0) { cp.lerp(q1.set(4, 1.4, 50), intro * .85); ca.lerp(q1.set(1.5, 5, 10), intro * .85); }
    q1.copy(cp).sub(ca); const R = q1.length(), az = Math.atan2(q1.x, q1.z) + yawS + mxS * .045 + (still ? 0 : sin(T * .11) * .014), el = clamp(Math.asin(q1.y / R) + pitchS + myS * .03 + (still ? 0 : sin(T * .17) * .004), -1.1, 1.2); cam.position.set(ca.x + R * sin(az) * cos(el), ca.y + R * sin(el), ca.z + R * cos(az) * cos(el));
    cam.position.y = max(cam.position.y, .9); if (cam.position.z < 34) cam.position.y = max(cam.position.y, height(cam.position.x, cam.position.z) + 1.4); cam.fov = s.f; cam.setViewOffset(W, H, -s.x * W * (1 - intro), s.y * H * (1 - intro), W, H); cam.lookAt(ca); cam.updateMatrixWorld();
    skyU.t.value = T; WU.t.value = T; WU.eye.value.copy(cam.position); fall.material.uniforms.t.value = T; fall.material.uniforms.eye.value.copy(cam.position);
    const L = look.lamp; glows.begin();
    let hp = 0; habits.forEach((h, i) => { h.lit += ((h.d.on ? 1 : 0) - h.lit) * e(5); hp += h.lit; const fl = 1 + .06 * sin(T * 5 + h.ph) + .04 * sin(T * 11 + h.ph * 3), hv = hover && hover.o === h ? 1 : 0; h.m.material.color.setRGB(.2, .15, .16).lerp(col.setRGB(2.1, .98, .42), h.lit * fl * .95); if (hv) h.m.material.color.lerp(hot, .4); h.m.rotation.z = still ? 0 : sin(T * 1.1 + h.ph) * .07; h.m.scale.setScalar(1.4 + hv * .35); glows.add(h.pos, amber, h.lit * .3 * fl * lerp(.55, 1, L) + hv * .3, 2.6); });
    const pc = habits.length ? hp / habits.length : 0; state.habitPct = pc; wallM.emissiveIntensity = (.1 + pc * 1.35) * lerp(.55, 1, L); lampTop.intensity = (6 + pc * 105) * L; skyU.aur.value += ((state.aur || 0) - skyU.aur.value) * e(.7);
    if (pc > .02) glows.add(q1.set(PX + .4, TOP + 4.4, PZ + 3), amber, pc * .17 * L, 21);
    miles.forEach((m, i) => { m.lit += (m.to - m.lit) * e(3); const c = C2[m.d.area] || amber, hv = hover && hover.o === m ? .5 : 0, fl = 1 + .05 * sin(T * 6 + i * 2); m.w.material.color.setRGB(.05, .04, .04).lerp(col.copy(hot).multiplyScalar(1.8), clamp(m.lit * fl + hv)); glows.add(m.pos, m.d.done ? amber : c, (m.lit * .75 + hv) * fl * lerp(.6, 1, L), 2.7); });
    youT.v += (youT.to - youT.v) * e(state.ready ? .9 : 60); if (miles.length) { you.copy(pathAt(youT.v)); you.y += .75 + (still ? 0 : sin(T * 1.6) * .08); glows.add(you, hot, 1.15, 2.1); glows.add(you, amber, .5, 5.2); for (let i = 1; i < 34; i++) { const t = youT.v * i / 34; const p = pathAt(t); p.y += .22; glows.add(p, amber, .26 * L * (.75 + .25 * sin(T * 2 - i * .5)), .75); } lampYou.position.copy(you).y += .5; lampYou.intensity = 15 * L; } else lampYou.intensity = 0;
    tasks.forEach(t => { t.lit += (1 - t.lit) * e(2); const b = sin(T * .9 + t.ph) * .06, hv = hover && hover.o === t ? 1 : 0; t.g.position.y = b - .02; t.g.rotation.z = sin(T * .7 + t.ph) * .035; t.mat.color.copy(t.c).multiplyScalar((1.15 + .06 * sin(T * 4 + t.ph) + hv * .5) * t.lit); glows.add(q1.copy(t.g.position).setY(b + .6), t.c, (.3 + hv * .35) * t.lit * lerp(.6, 1, L), 4.4); });
    rising = rising.filter(t => { t.k += dt / 7; const u = t.k, y = 26 * u * u + 3 * u; t.g.position.set(t.from.x + sin(u * 5 + t.ph) * 1.2 * u, y, t.from.z - u * 9); t.g.rotation.y += dt * .3; const f = sstep(1, .7, u); t.mat.color.copy(t.c).multiplyScalar(1.5 * f); t.mat.opacity = f; glows.add(q1.copy(t.g.position).setY(y + .6), t.c, .9 * f, 5.5); if (u >= 1) { gT.remove(t.g); return false; } return true; });
    pulses = pulses.filter(p => { p.t += dt / 1.1; const f = 1 - p.t; if (f <= 0) return false; glows.add(p.p, p.c, f * f * 1.3, 3 + p.t * 8); return true; });
    shells = shells.filter(b => { b.t += dt; if (b.t < 0) return true; const u = b.t / 1.15; if (u < 1) { glows.add(q1.set(b.x, lerp(TOP + 6, b.y, 1 - (1 - u) ** 2), b.z), hot, .8, 1.6); return true; } for (let i = 0; i < 46; i++) { const a = i * 2.39996, h = 1 - 2 * (i + .5) / 46, r = Math.sqrt(1 - h * h), v = 8.5 * (.85 + .3 * hash(i, b.y | 0)); sparks.push({ p: V3(b.x, b.y, b.z), v: V3(cos(a) * r * v, h * v, sin(a) * r * v), t: 0, c: b.c }); } return false; });
    sparks = sparks.filter(k => { k.t += dt / 2.3; if (k.t >= 1) return false; k.v.multiplyScalar(Math.exp(-dt * 1.35)); k.v.y -= dt * 2.1; k.p.addScaledVector(k.v, dt); const f = 1 - k.t; glows.add(k.p, k.c, f * f * 1.5 * (.7 + .3 * sin(k.t * 60 + k.p.x * 9)), 1.7); return true; });
    const w = state.waiting ? 1 : 0; gate.userData.v = (gate.userData.v || 0) + (w - (gate.userData.v || 0)) * e(2); const gv = gate.userData.v, br = .8 + .2 * sin(T * 1.8); gateM.emissiveIntensity = gv * .42 * br; lampGate.intensity = (gv * 95 * br + 7) * lerp(.5, 1, L); lampGate.color.copy(amber).lerp(red, gv); if (gv > .02) { glows.add(q1.set(3, 4.6, 31.4), red, gv * .3 * br, 13); }
    glows.end(); renderer.render(scene, cam); labels(); }
  const C2 = { TRADING: C('#ff9a3c'), WEALTH: C('#5c9dff'), HEALTH: C('#4fdc9a'), GROWTH: C('#a987ff'), LIFE: C('#e0a878') };

  /* ---------- names over the world ---------- */
  const proj = v => { q1.copy(v).project(cam); return q1.z > 1 ? null : [(q1.x * .5 + .5) * W, (-q1.y * .5 + .5) * H]; };
  function labels() { if (!opts.tip) return; const show = []; const near = 1 - clamp(abs(stS - 4) * 3); if (near > .02) miles.forEach(m => { if (!m.d.done) { const p = proj(m.pos.clone().add(V3(0, .55, 0))); if (p) show.push({ k: m.d.id, x: p[0], y: p[1], o: near, t: m.d.name, s: m.d.note }); } }); if (hover) { const o = hover.o, p = hover.kind === 'gate' ? proj(V3(3, 7, 31)) : proj((o.pos || o.g.position).clone().add(V3(0, hover.kind === 'task' ? 1.5 : .5, 0))); if (p && !show.some(s => s.k === o.d?.id)) show.push({ k: 'hover', x: p[0], y: p[1], o: 1, t: hover.kind === 'gate' ? 'Journal' : o.d.name, s: hover.kind === 'gate' ? (state.waiting ? state.waiting + ' waiting' : 'Nothing waiting') : o.d.note }); } opts.tip(show); }

  /* ---------- touch, mouse ---------- */
  function pick(x, y) { let best = null, bd = tall ? 30 : 24; const tst = (o, v, kind, r = 1) => { const p = proj(v); if (!p) return; const d = hypot(p[0] - x, p[1] - y) / r; if (d < bd) { bd = d; best = { kind, o }; } }; habits.forEach(h => tst(h, h.pos, 'habit')); miles.forEach(m => tst(m, m.pos, 'mile')); tasks.forEach(t => tst(t, t.g.position.clone().setY(.6), 'task', 1.4)); if (!best) { for (const v of [V3(3, 6, 31), V3(.7, 3, 31), V3(5.3, 3, 31)]) tst({ pos: v }, v, 'gate', 1.6); }
    if (!best) { const a = proj(V3(PX, TOP + 1, PZ)), b = proj(V3(PX, TOP + 12, PZ)); if (a && b && y < a[1] && y > b[1] && abs(x - a[0]) < (a[1] - b[1]) * .3) best = { kind: 'pagoda', o: null }; } return best; }
  let dragging = false, sx = 0, sy = 0, y0 = 0, p0 = 0, moved = 0;
  canvas.addEventListener('pointerdown', e => { dragging = true; moved = 0; sx = e.clientX; sy = e.clientY; y0 = yaw; p0 = pitch; if (e.pointerType === 'mouse') canvas.setPointerCapture(e.pointerId); introT = max(introT, .9); dirty(); });
  addEventListener('pointermove', e => { if (!on) return; if (e.pointerType === 'mouse') { mx = e.clientX / W * 2 - 1; my = e.clientY / H * 2 - 1; dirty(500); } if (dragging) { const dx = e.clientX - sx, dy = e.clientY - sy; moved = max(moved, hypot(dx, dy)); yaw = clamp(y0 - dx / W * 1.6, -1, 1); if (e.pointerType === 'mouse') pitch = clamp(p0 + dy / H * .7, -.25, .45); dirty(); } else if (e.pointerType === 'mouse' && e.target === canvas) { const h = pick(e.clientX, e.clientY); hover = h && h.kind !== 'pagoda' ? h : null; canvas.style.cursor = h ? 'pointer' : 'grab'; } else if (e.pointerType === 'mouse') hover = null; });
  const up = e => { if (!dragging) return; dragging = false; dirty(1600); if (moved < 7 && e.type === 'pointerup') { const h = pick(e.clientX, e.clientY); if (e.pointerType !== 'mouse') { hover = h && h.kind !== 'pagoda' ? h : null; clearTimeout(up.t); up.t = setTimeout(() => { hover = null; dirty(); }, 2600); } if (h && opts.onPick) opts.onPick(h.kind, h.o && h.o.d ? h.o.d.id : null, Math.round(stS)); } };
  addEventListener('pointerup', up); addEventListener('pointercancel', up); addEventListener('resize', () => { if (on) resize(true); });
  document.addEventListener('visibilitychange', () => { if (on) { cancelAnimationFrame(raf); if (!document.hidden) { last = performance.now(); setClock(); raf = requestAnimationFrame(frame); } } });
  canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); on = false; opts.onLost && opts.onLost(); });

  return {
    start(o = {}) { if (on) return; on = true; introT = o.intro && !still ? 0 : 1; stS = st; resize(); setClock(); last = performance.now(); raf = requestAnimationFrame(frame); },
    stop() { on = false; cancelAnimationFrame(raf); }, station(s) { if (abs(s - st) > .0005) { st = s; dirty(); if (s > .02) introT = 1; } },
    jump() { stS = st; }, update(d) { setHabits(d.habits); setMiles(d.miles); setTasks(d.tasks); state.waiting = d.waiting; if (state.ready && d.won > state.won && !still) celebrate(); state.won = d.won || 0; state.aur = d.habits.length ? pow(d.habits.filter(h => h.on).length / d.habits.length, 2.2) : 0; if (!state.ready) { habits.forEach(h => h.lit = h.d.on ? 1 : 0); miles.forEach(m => m.lit = m.to); youT.v = youT.to; } state.ready = true; dirty(1500); },
    clock: setClock, celebrate, step, resize, info: () => ({ calls: renderer.info.render.calls, tris: renderer.info.render.triangles, dpr }) };
}
