// See-through look, step 2: turns the summed tissue density into light, adds the soft halo. Output is premultiplied, so it also sits on top of the webcam picture.
import * as THREE from 'three';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';
import { look } from './look.js';

const vertexShader = 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }';
const LIGHT = `uniform sampler2D uSum; uniform float uBright, uContrast, uTint; varying vec2 vUv;
  vec4 light() { vec4 s = texture2D(uSum, vUv); vec2 px = 1.5 / vec2(textureSize(uSum, 0));
    vec4 n1 = texture2D(uSum, vUv + vec2(px.x, 0.0)), n2 = texture2D(uSum, vUv - vec2(px.x, 0.0)), n3 = texture2D(uSum, vUv + vec2(0.0, px.y)), n4 = texture2D(uSum, vUv - vec2(0.0, px.y));
    if (s.a < 0.6 * min(min(n1.a, n2.a), min(n3.a, n4.a))) s = (n1 + n2 + n3 + n4) * 0.25;   // single dark pixels come from tiny cracks in a mesh
    if (s.a < 0.002) return vec4(0.0);
    vec3 c = clamp(s.rgb / s.a, 0.0, 1.0); c = mix(c, vec3(0.5, 0.78, 1.0) * (0.25 + dot(c, vec3(0.3, 0.55, 0.15))), uTint);
    float a = 1.0 - exp(-0.5 * pow(s.a * 2.0, uContrast)); return vec4(c * a * (1.0 + 0.35 * a) * uBright, a); }`;
const pass = (uniforms, fragmentShader, extra = {}) => new FullScreenQuad(new THREE.ShaderMaterial({ uniforms, vertexShader, fragmentShader, depthTest: false, depthWrite: false, toneMapped: false, ...extra }));

export function createXray(renderer, anatomy) {
  const target = (o) => new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, depthBuffer: false, ...o });
  const sum = target({ samples: 4 }), a = target(), b = target(), size = new THREE.Vector2(), clear = new THREE.Color();
  const base = { uSum: { value: sum.texture }, uBright: look.bright, uContrast: look.contrast, uTint: look.tint };
  const first = pass(base, LIGHT + 'void main() { gl_FragColor = vec4(light().rgb, 1.0); }');
  const step = { uMap: { value: null }, uStep: { value: new THREE.Vector2() } };
  const blur = pass(step, `uniform sampler2D uMap; uniform vec2 uStep; varying vec2 vUv; void main() { vec3 s = vec3(0.0); float n = 0.0;
    for (int i = -16; i <= 16; i++) { float x = float(i) / 7.0, w = exp(-0.5 * x * x); s += texture2D(uMap, vUv + uStep * float(i)).rgb * w; n += w; } gl_FragColor = vec4(s / n, 1.0); }`);
  const last = pass({ ...base, uHalo: { value: a.texture }, uGlow: look.glow, uClear: look.clear }, LIGHT + `uniform sampler2D uHalo; uniform float uGlow, uClear;
    void main() { vec4 l = light(); vec3 h = texture2D(uHalo, vUv).rgb * uGlow, c = l.rgb + h * (1.0 - 0.75 * l.a); float m = max(c.r, max(c.g, c.b));
      if (m > 0.6) c *= (0.6 + 0.4 * (1.0 - exp((0.6 - m) / 0.4))) / m;   // bright areas ease off instead of burning out
      // The browser blends after gamma encoding, so cover is encoded too. Otherwise a light room washes everything out.
      gl_FragColor = sRGBTransferOETF(vec4(c, 1.0)); float halo = max(h.r, max(h.g, h.b)); gl_FragColor = vec4(gl_FragColor.rgb * (1.0 - 0.6 * uClear), pow(1.0 - (1.0 - l.a) * exp(-halo), 1.0 / 2.2) * (1.0 - uClear));
    }`, { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor });
  const draw = (quad, to) => { renderer.setRenderTarget(to); quad.render(renderer); };
  return { render(scene, camera, distance) {
    renderer.getDrawingBufferSize(size); const w = Math.ceil(size.x / 4), h = Math.ceil(size.y / 4);
    if (sum.width !== size.x || sum.height !== size.y) { sum.setSize(size.x, size.y); a.setSize(w, h); b.setSize(w, h); }
    anatomy.xray.centre.value = distance; const bg = scene.background, alpha = renderer.getClearAlpha(); renderer.getClearColor(clear);
    scene.background = null; renderer.setClearColor(0, 0); renderer.setRenderTarget(sum); renderer.clear(); renderer.render(scene, camera); scene.background = bg;
    if (look.glow.value > 0) { draw(first, a); const s = 0.06 * look.spread.value / 7;   // halo width as a share of the picture height, so it looks the same at any size
      step.uMap.value = a.texture; step.uStep.value.set(s * h / w, 0); draw(blur, b); step.uMap.value = b.texture; step.uStep.value.set(0, s); draw(blur, a); }
    renderer.setRenderTarget(null); renderer.setClearColor(bg || clear, bg ? 1 : 0); renderer.clear();
    const auto = renderer.autoClear; renderer.autoClear = false; last.render(renderer); renderer.autoClear = auto; renderer.setClearColor(clear, alpha);
  } };
}
