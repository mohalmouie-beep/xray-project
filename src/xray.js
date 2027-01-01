// See-through look, step 2: turns the summed tissue density into light. Output is premultiplied, so it can also sit on top of the webcam picture.
import * as THREE from 'three';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';

export function createXray(renderer, anatomy) {
  const rt = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4, depthBuffer: false }), size = new THREE.Vector2(), clear = new THREE.Color();
  const quad = new FullScreenQuad(new THREE.ShaderMaterial({
    uniforms: { uSum: { value: rt.texture } }, depthTest: false, depthWrite: false, toneMapped: false, transparent: true,
    blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    vertexShader: 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
    fragmentShader: `uniform sampler2D uSum; varying vec2 vUv;
      void main() { vec4 s = texture2D(uSum, vUv); float d = max(s.a, 0.0), a = 1.0 - exp(-d); vec3 c = clamp(s.rgb / max(s.a, 0.001), 0.0, 1.0);
        gl_FragColor = vec4(c * a * (1.0 + 0.35 * a), a); if (d < 0.002) gl_FragColor = vec4(0.0);
        #include <colorspace_fragment>
      }` }));
  return { render(scene, camera, distance) {
    renderer.getDrawingBufferSize(size); if (rt.width !== size.x || rt.height !== size.y) rt.setSize(size.x, size.y);
    anatomy.xray.centre.value = distance; const bg = scene.background, alpha = renderer.getClearAlpha(); renderer.getClearColor(clear);
    scene.background = null; renderer.setClearColor(0, 0); renderer.setRenderTarget(rt); renderer.clear(); renderer.render(scene, camera);
    renderer.setRenderTarget(null); scene.background = bg; renderer.setClearColor(bg || clear, bg ? 1 : alpha); renderer.clear();
    const auto = renderer.autoClear; renderer.autoClear = false; quad.render(renderer); renderer.autoClear = auto; renderer.setClearColor(clear, alpha);
  } };
}
