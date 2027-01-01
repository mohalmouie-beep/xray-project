import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { loadAnatomy } from './anatomy.js';
import { createXray } from './xray.js';
import { CONTROLS, PRESETS, look, restore, settings, use } from './look.js';
import { t } from './strings.js';
const $ = (s) => document.querySelector(s), el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e; };
const q = new URLSearchParams(location.search), canvas = $('#c'), panel = $('#panel');
panel.textContent = t.loading; if (q.has('clean')) document.body.classList.add('clean');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: q.has('clean') });
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.95; renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
const scene = new THREE.Scene(); scene.background = new THREE.Color(0x11151b);
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.45;
const key = new THREE.DirectionalLight(0xfff1e0, 2.2); key.position.set(150, 250, 400); const rim = new THREE.DirectionalLight(0x8fb8ff, 1.6); rim.position.set(-250, 120, -300); scene.add(key, rim);
const camera = new THREE.PerspectiveCamera(28, 1, 5, 5000), controls = new OrbitControls(camera, canvas); controls.enableDamping = true;
const A = await loadAnatomy(import.meta.env.BASE_URL), P = A.data.parts; scene.add(A.root);
const xray = createXray(renderer, A); $('#credit').textContent = A.data.credit;
const state = { region: q.get('region') || 'head', on: new Set((q.get('on') || 'skeleton').split(',')), look: q.get('look') || 'solid', back: q.get('back') || 'dark', tuning: true, op: {}, hidden: new Set(), solo: null };
for (const o of (q.get('op') || '').split(',').filter(Boolean)) state.op[o.split(':')[0]] = +o.split(':')[1];
if (q.has('solo')) state.solo = P.findIndex((p) => p.name.toLowerCase() === q.get('solo').toLowerCase() && p.region === state.region);
const view = { head: [0, -5, 640], hand_left: [0, -55, 560], hand_right: [0, -55, 560] };
function frame() { const [x, y, d] = view[state.region], a = (+q.get('az') || 0) * Math.PI / 180, e = (+q.get('el') || 0) * Math.PI / 180; controls.target.set(x, y, 0); camera.position.set(x + d * Math.sin(a) * Math.cos(e), y + d * Math.sin(e), d * Math.cos(a) * Math.cos(e)); }
function apply() {
  P.forEach((p, i) => { const vis = p.region === state.region && (state.solo !== null ? state.solo === i : state.on.has(p.system) && !state.hidden.has(i));
    A.setOpacity(i, vis ? (state.op[p.system] ?? 1) * (p.tissue === 'transparent' ? 0.1 : 1) : 0); });
  A.setLook(state.look === 'xray');
  for (const g of Object.values(A.meshes)) g.visible = g.userData.region === state.region;
}
if (q.has('preset') || q.has('tune')) use({ ...PRESETS[q.get('preset')], ...Object.fromEntries((q.get('tune') || '').split(',').filter(Boolean).map((x) => x.split(':'))) }, false); else if (!q.has('clean')) restore();
// Look controls: sliders act at once and are remembered in this browser.
function tuner() {
  const d = el('details', { className: 'tuner', open: state.tuning }, el('summary', {}, el('b', { textContent: t.tuning }))); d.ontoggle = () => (state.tuning = d.open);
  const pre = el('div', { className: 'seg wrap' }); d.append(pre);
  for (const k in PRESETS) pre.append(el('button', { textContent: t.presets[k], onclick: () => { use(PRESETS[k]); build(); } }));
  for (const [k, [min, max]] of Object.entries(CONTROLS)) { const [name, hint] = t.controls[k], out = el('output', { textContent: (+look[k].value).toFixed(2) });
    const s = el('input', { type: 'range', min, max, step: 0.01, value: look[k].value, oninput: () => { use({ ...settings(), [k]: +s.value }); out.textContent = (+s.value).toFixed(2); } }); s.setAttribute('aria-label', name); s.dataset.k = k;
    d.append(el('label', { className: 'tune' }, el('span', { textContent: name }), out, s, el('small', { textContent: hint }))); }
  const copy = el('button', { textContent: t.copy, onclick: async () => { const text = JSON.stringify(settings()); try { await navigator.clipboard.writeText(text); copy.textContent = t.copied; } catch { prompt(t.copy, text); } } });
  d.append(el('div', { className: 'seg' }, el('button', { textContent: t.reset, onclick: () => { use({}); build(); } }), copy)); return d;
}
// Backgrounds to judge the look on. Camera is the plain, unmirrored picture on this computer only: no tracking, nothing is sent or saved.
const video = $('#cam'), dark = scene.background, light = new THREE.Color(0xdfe5ec); let stream = null, camError = false;
async function setBack(k) {
  state.back = k; camError = false; if (stream && k !== 'camera') { stream.getTracks().forEach((x) => x.stop()); stream = null; video.srcObject = null; }
  if (k === 'camera' && !stream) try { const s = await navigator.mediaDevices.getUserMedia({ video: { width: 1280, height: 720 } }); if (state.back !== 'camera') { s.getTracks().forEach((x) => x.stop()); return; } stream = s; video.srcObject = s; await video.play(); } catch (e) { console.warn(e); if (state.back === 'camera') { state.back = 'dark'; camError = true; } }
  scene.background = { dark, light, camera: null }[state.back]; video.hidden = state.back !== 'camera'; build();
}
function backs() {
  const r = el('div', { className: 'seg' }); r.setAttribute('role', 'group'); r.setAttribute('aria-label', t.background);
  for (const k in t.backgrounds) { const b = el('button', { textContent: t.backgrounds[k], onclick: () => setBack(k) }); b.setAttribute('aria-pressed', k === state.back); r.append(b); }
  return el('div', {}, el('div', { className: 'group', textContent: t.background }), r, ...(camError ? [el('p', { className: 'warn', textContent: t.cameraError })] : []));
}
function build() {
  const open = new Set([...panel.querySelectorAll('details[open]')].map((d) => d.dataset.s)), term = panel.querySelector('input[type=search]')?.value || '';
  panel.replaceChildren(el('h1', { textContent: t.title }));
  const seg = el('div', { className: 'seg' });
  for (const r in t.regions) { const b = el('button', { textContent: t.regions[r], onclick: () => { state.region = r; state.solo = null; frame(); apply(); build(); } }); b.setAttribute('aria-pressed', r === state.region); seg.append(b); }
  const looks = el('div', { className: 'seg' }); panel.append(seg, looks);
  for (const k in t.looks) { const b = el('button', { textContent: t.looks[k], onclick: () => { state.look = k; apply(); build(); } }); b.setAttribute('aria-pressed', k === state.look); looks.append(b); }
  if (state.look === 'xray') panel.append(tuner()); panel.append(backs());
  const box = el('input', { type: 'search', placeholder: t.search, value: term }), list = el('div'); box.setAttribute('aria-label', t.search); box.oninput = () => fill();
  panel.append(box); if (state.solo !== null || state.hidden.size) panel.append(el('button', { textContent: t.all, onclick: () => { state.solo = null; state.hidden.clear(); apply(); build(); } })); panel.append(list);
  const partRow = (p, i) => { const c = el('input', { type: 'checkbox', checked: !state.hidden.has(i), onchange: () => { state.hidden[c.checked ? 'delete' : 'add'](i); state.on.add(p.system); apply(); build(); } }); c.setAttribute('aria-label', p.name);
    const s = el('button', { textContent: t.solo, onclick: () => { state.solo = state.solo === i ? null : i; apply(); build(); } }); s.setAttribute('aria-pressed', state.solo === i);
    const r = el('div', { className: 'row part' }, c, el('span', { textContent: p.name }), s); r.onmouseenter = () => (A.hover.value = i); r.onmouseleave = () => (A.hover.value = -1); return r; };
  function fill() {
    list.replaceChildren(); const s = box.value.trim().toLowerCase();
    if (s) { const hits = P.map((p, i) => [p, i]).filter(([p]) => p.region === state.region && p.name.toLowerCase().includes(s)); list.append(...(hits.length ? hits.slice(0, 80).map((h) => partRow(...h)) : [el('p', { textContent: t.none })])); return; }
    for (const sys in t.systems) { const ps = P.map((p, i) => [p, i]).filter(([p]) => p.region === state.region && p.system === sys); if (!ps.length) continue;
      const c = el('input', { type: 'checkbox', checked: state.on.has(sys), onclick: (e) => { e.stopPropagation(); state.on[c.checked ? 'add' : 'delete'](sys); state.solo = null; apply(); } }); c.setAttribute('aria-label', t.systems[sys]);
      const o = el('input', { type: 'range', min: 0.05, max: 1, step: 0.05, value: state.op[sys] ?? 1, oninput: () => { state.op[sys] = +o.value; apply(); }, onclick: (e) => e.stopPropagation() }); o.setAttribute('aria-label', t.systems[sys] + ' ' + t.opacity);
      const d = el('details', { open: open.has(sys) }, el('summary', {}, c, el('b', { textContent: t.systems[sys] }), o)); d.dataset.s = sys; let last;
      const body = () => { if (d.open && d.children.length === 1) for (const [p, i] of ps.sort((a, b) => a[0].group.localeCompare(b[0].group) || a[0].name.localeCompare(b[0].name))) { if (p.group !== last) d.append(el('div', { className: 'group', textContent: (last = p.group) })); d.append(partRow(p, i)); } };
      d.ontoggle = body; body(); list.append(d); }
  }
  fill();
}
addEventListener('keydown', (e) => { if (e.target.type === 'search') return; const s = Object.keys(t.systems)[+e.key - 1]; if (s) { state.on[state.on.has(s) ? 'delete' : 'add'](s); state.solo = null; apply(); build(); } if (e.key.toLowerCase() === 'h') document.body.classList.toggle('clean'); });
function size() { const w = innerWidth, h = innerHeight, side = document.body.classList.contains('clean') || w <= 640 ? 0 : 300; renderer.setSize(w, h, false); camera.aspect = w / h; if (side) camera.setViewOffset(w, h, -side / 2, 0, w, h); else camera.clearViewOffset(); camera.updateProjectionMatrix(); }
addEventListener('resize', size); size(); frame(); apply(); build(); if (state.back !== 'dark') setBack(state.back);
renderer.setAnimationLoop(() => { controls.update(); if (state.look === 'xray') xray.render(scene, camera, camera.position.distanceTo(controls.target)); else renderer.render(scene, camera); window.__ready = true; });
