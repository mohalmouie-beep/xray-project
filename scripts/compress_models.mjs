// work/glb_raw/*.glb -> public/models/*.glb with meshopt compression. _PART stays an exact integer.
import { NodeIO } from '@gltf-transform/core';
import { EXTMeshoptCompression, KHRMeshQuantization } from '@gltf-transform/extensions';
import { reorder, quantize } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer';
import fs from 'node:fs';
await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions([EXTMeshoptCompression, KHRMeshQuantization])
  .registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
fs.mkdirSync('public/models', { recursive: true });
let total = 0;
for (const f of fs.readdirSync('work/glb_raw').filter((f) => f.endsWith('.glb')).sort()) {
  const doc = await io.read('work/glb_raw/' + f);
  const ids = (d) => [...new Set(Array.from(d.getRoot().listMeshes()[0].listPrimitives()[0].getAttribute('_PART').getArray()).filter((_, i) => i % 2 === 0))].sort((a, b) => a - b).join();
  const before = ids(doc);
  await doc.transform(reorder({ encoder: MeshoptEncoder }), quantize({ pattern: /^(POSITION|NORMAL)$/, quantizePosition: 14, quantizeNormal: 10 }));
  doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
  await io.write('public/models/' + f, doc);
  if (ids(await io.read('public/models/' + f)) !== before) throw new Error('part ids changed in ' + f);
  const s = fs.statSync('public/models/' + f).size; total += s; console.log(f, (s / 1e6).toFixed(2), 'MB');
}
console.log('total', (total / 1e6).toFixed(1), 'MB');
