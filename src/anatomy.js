// Loads the per-system GLB files and controls every structure through one small data texture (RGB colour, A opacity).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { look } from './look.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

export async function loadAnatomy(base = './') {
  const data = await (await fetch(base + 'parts.json')).json();
  const W = 1024, px = new Float32Array(W * 8), tex = new THREE.DataTexture(px, W, 2, THREE.RGBAFormat, THREE.FloatType);
  const col = new THREE.Color();
  data.parts.forEach((p, i) => { col.set(p.colour); px.set([col.r, col.g, col.b, 1], i * 4); });
  tex.needsUpdate = true;
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), root = new THREE.Group(), meshes = {}, hover = { value: -1 };
  // See-through look: every surface adds -distance (front) or +distance (back), so the sum is the tissue thickness in mm along
  // the line of sight, like an X-ray. Edges add a little extra so shapes stay readable. No sorting needed.
  // Per system: density per mm, extra at edges, brightness.
  const DENSITY = { skeleton: [0.045, 0.2, 1], muscles: [0.02, 0.18, 1.9], vessels: [0.3, 0.5, 1.7], brain: [0.007, 0.22, 1.1], eyes: [0.05, 0.3, 1.3], skin: [0.006, 0.14, 1.1] }, SKULL = [0.014, 0.17, 1];
  // The models are cut open at the neck and wrist. Distances are measured from that cut, so a missing end cap adds exactly zero.
  const CUT_Y = { head: -125, hand_left: 56.72, hand_right: 56.66 };
  const xray = { centre: { value: 600 } };
  // One colour per structure here (thickness needs the same colour going in and coming out), tendon share averaged, brightness capped.
  const seeThroughColours = (at, sys) => { const n = {}, sum = {}, T = [0.78, 0.71, 0.58];
    for (let i = 0; i < at.count; i++) { const k = Math.round(at.getX(i)); n[k] = (n[k] || 0) + 1; sum[k] = (sum[k] || 0) + at.getY(i) / 255; }
    for (const k in n) { const w = sum[k] / n[k], c = T.map((t, j) => (px[k * 4 + j] * (1 - w) + t * w) * DENSITY[sys][2]), f = Math.min(1, 0.72 / Math.max(...c)); c.forEach((v, j) => (px[(W + +k) * 4 + j] = v * f)); }
    tex.needsUpdate = true; };
  const xrayMaterial = (sys, region) => new THREE.ShaderMaterial({
    uniforms: { uParts: { value: tex }, uHover: hover, uCentre: xray.centre, uStrength: look.strength, uEdge: look.edge, uSharp: look.sharp, uDensity: { value: new THREE.Vector2(...(region === 'head' && sys === 'skeleton' ? SKULL : DENSITY[sys])) }, uCutY: { value: CUT_Y[region] } },
    side: THREE.DoubleSide, transparent: true, depthTest: false, depthWrite: false, toneMapped: false,
    blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneFactor,
    vertexShader: `attribute vec2 _part; uniform sampler2D uParts; uniform float uHover; varying vec4 vPart; varying vec3 vPos, vN; varying float vY;
      void main() { int i = int(_part.x + 0.5); vPart = vec4(texelFetch(uParts, ivec2(i, 1), 0).rgb, texelFetch(uParts, ivec2(i, 0), 0).a);
        if (abs(_part.x - uHover) < 0.5) vPart = vec4(0.35, 0.68, 1.0, vPart.a * 2.0);
        vec4 p = modelViewMatrix * vec4(position, 1.0); vPos = p.xyz; vY = (modelMatrix * vec4(position, 1.0)).y; vN = normalMatrix * normal; gl_Position = vPart.a < 0.004 ? vec4(2.0, 2.0, 2.0, 1.0) : projectionMatrix * p; }`,
    fragmentShader: `uniform float uCentre, uStrength, uEdge, uSharp; uniform float uCutY; uniform vec2 uDensity; varying vec4 vPart; varying vec3 vPos, vN; varying float vY;
      void main() { float d = length(vPos), dy = vY - cameraPosition.y, c = abs(dy) < 0.01 ? uCentre : clamp(d * (uCutY - cameraPosition.y) / dy, uCentre - 200.0, uCentre + 200.0), rim = pow(1.0 - abs(dot(normalize(vN), vPos / d)), uSharp);
        float a = uStrength * vPart.a * ((gl_FrontFacing ? c - d : d - c) * uDensity.x + rim * uDensity.y * uEdge); gl_FragColor = vec4(vPart.rgb * a, a); }` });
  const material = (sys, clear) => {
    const m = new THREE.MeshStandardMaterial({ roughness: sys === 'skeleton' ? 0.62 : sys === 'eyes' ? 0.3 : 0.48, side: THREE.DoubleSide, transparent: clear, depthWrite: !clear });
    m.onBeforeCompile = (s) => {
      s.uniforms.uParts = { value: tex }; s.uniforms.uHover = hover;
      s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
        attribute vec2 _part; uniform sampler2D uParts; uniform float uHover; varying vec4 vPart; varying float vHot; varying float vTendon;`)
        .replace('#include <begin_vertex>', `#include <begin_vertex>
        vPart = texelFetch(uParts, ivec2(int(_part.x + 0.5), 0), 0); vTendon = _part.y / 255.0; vHot = abs(_part.x - uHover) < 0.5 ? 1.0 : 0.0;`)
        .replace('#include <project_vertex>', `#include <project_vertex>
        if (vPart.a < 0.004 || (vPart.a < 0.995) != ${clear}) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);`);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec4 vPart; varying float vHot; varying float vTendon;')
        .replace('#include <color_fragment>', 'diffuseColor.rgb *= mix(mix(vPart.rgb, vec3(0.78, 0.71, 0.58), vTendon), vec3(0.35, 0.68, 1.0), vHot * 0.6); diffuseColor.a *= vPart.a;');
    };
    m.customProgramCacheKey = () => 'part' + clear; return m;
  };
  await Promise.all(Object.keys(data.files).map(async (f) => {
    const g = await loader.loadAsync(base + 'models/' + f + '.glb'); g.scene.updateMatrixWorld(true);
    let src; g.scene.traverse((o) => { if (o.isMesh) src = o; });
    const sys = f.slice(f.lastIndexOf('_') + 1), reg = f.slice(0, f.lastIndexOf('_')), grp = new THREE.Group();
    for (const clear of [false, true]) { const m = new THREE.Mesh(src.geometry, material(sys, clear)); m.applyMatrix4(src.matrixWorld); m.renderOrder = clear ? 1 : 0; m.frustumCulled = false; grp.add(m); }
    seeThroughColours(src.geometry.attributes._part, sys);
    const x = new THREE.Mesh(src.geometry, xrayMaterial(sys, reg)); x.applyMatrix4(src.matrixWorld); x.frustumCulled = false; x.visible = false; grp.add(x);
    grp.userData = { region: reg, system: sys }; meshes[f] = grp; root.add(grp);
  }));
  return { data, root, meshes, hover, xray,
    setLook(seeThrough) { for (const g of Object.values(meshes)) g.children.forEach((m, k) => (m.visible = (k === 2) === seeThrough)); },
    setOpacity(i, a) { px[i * 4 + 3] = a; tex.needsUpdate = true; }, getOpacity: (i) => px[i * 4 + 3] };
}
