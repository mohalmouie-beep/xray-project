// Loads the per-system GLB files and controls every structure through one small data texture (RGB colour, A opacity).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

export async function loadAnatomy(base = './') {
  const data = await (await fetch(base + 'parts.json')).json();
  const W = 1024, px = new Float32Array(W * 4), tex = new THREE.DataTexture(px, W, 1, THREE.RGBAFormat, THREE.FloatType);
  const col = new THREE.Color();
  data.parts.forEach((p, i) => { col.set(p.colour); px.set([col.r, col.g, col.b, 1], i * 4); });
  tex.needsUpdate = true;
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), root = new THREE.Group(), meshes = {}, hover = { value: -1 };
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
    grp.userData = { region: reg, system: sys }; meshes[f] = grp; root.add(grp);
  }));
  return { data, root, meshes, hover,
    setOpacity(i, a) { px[i * 4 + 3] = a; tex.needsUpdate = true; }, getOpacity: (i) => px[i * 4 + 3] };
}
