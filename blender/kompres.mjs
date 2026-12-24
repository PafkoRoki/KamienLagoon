// Kompresja modelu na strone (EXT_meshopt_compression, dekoder jest juz w drei). node blender/kompres.mjs wejscie.glb wyjscie.glb
import fs from 'node:fs'; import { MeshoptEncoder as E, MeshoptDecoder as D } from 'meshoptimizer'; await E.ready; await D.ready;
const [,, we, wy] = process.argv, b = fs.readFileSync(we), jl = b.readUInt32LE(12), g = JSON.parse(b.subarray(20, 20 + jl)), bin = b.subarray(20 + jl + 8);
const SZ = { 5121: 1, 5123: 2, 5125: 4, 5126: 4 }, N = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 }, idx = new Set(), uz = new Map();
g.meshes.forEach(m => m.primitives.forEach(p => { if (p.indices !== undefined && (p.mode ?? 4) === 4) idx.add(p.indices); }));
g.accessors.forEach((a, i) => { const l = uz.get(a.bufferView) ?? []; l.push(i); uz.set(a.bufferView, l); });
const out = []; let off = 0, fall = 0, blad = 0, ile = 0; const dop = u => { const o = off; out.push(Buffer.from(u)); off += u.length; const r = (4 - off % 4) % 4; if (r) { out.push(Buffer.alloc(r)); off += r; } return o; };
g.bufferViews.forEach((v, i) => {
  const src = bin.subarray(v.byteOffset ?? 0, (v.byteOffset ?? 0) + v.byteLength), ac = uz.get(i) ?? [], a = g.accessors[ac[0]], st = a && SZ[a.componentType] * N[a.type];
  if (ac.length !== 1 || v.byteStride || (!idx.has(ac[0]) && st % 4) || (idx.has(ac[0]) && a.count % 3)) { v.byteOffset = dop(src); v.buffer = 0; return; }
  const kopia = new Uint8Array(src), tri = idx.has(ac[0]), fl = !tri && a.componentType === 5126; let dane = kopia, ext = { buffer: 0, byteStride: st, count: a.count, mode: tri ? 'TRIANGLES' : 'ATTRIBUTES' };
  if (fl) { dane = E.encodeFilterExp(new Float32Array(kopia.buffer), a.count, st, 19); ext.filter = 'EXPONENTIAL'; }
  const c = E.encodeGltfBuffer(dane, a.count, st, ext.mode), t = new Uint8Array(a.count * st); D.decodeGltfBuffer(t, a.count, st, c, ext.mode, ext.filter);
  if (fl) { const p = new Float32Array(kopia.buffer), q = new Float32Array(t.buffer); for (let k = 0; k < p.length; k++) blad = Math.max(blad, Math.abs(p[k] - q[k])); }
  ext.byteOffset = dop(c); ext.byteLength = c.length; v.buffer = 1; v.byteOffset = fall; fall += (v.byteLength + 3) & ~3; v.extensions = { EXT_meshopt_compression: ext }; ile++;
});
g.buffers = [{ byteLength: off }, { byteLength: fall, extensions: { EXT_meshopt_compression: { fallback: true } } }];
for (const k of ['extensionsUsed', 'extensionsRequired']) g[k] = [...new Set([...(g[k] ?? []), 'EXT_meshopt_compression'])];
let j = Buffer.from(JSON.stringify(g)); j = Buffer.concat([j, Buffer.alloc((4 - j.length % 4) % 4, 32)]); const n = Buffer.concat(out), h = Buffer.alloc(20), h2 = Buffer.alloc(8);
h.write('glTF', 0); h.writeUInt32LE(2, 4); h.writeUInt32LE(28 + j.length + n.length, 8); h.writeUInt32LE(j.length, 12); h.writeUInt32LE(0x4E4F534A, 16); h2.writeUInt32LE(n.length, 0); h2.writeUInt32LE(0x004E4942, 4);
fs.writeFileSync(wy, Buffer.concat([h, j, h2, n])); console.log('skompresowane widoki', ile, 'z', g.bufferViews.length, 'rozmiar MB', ((28 + j.length + n.length) / 1e6).toFixed(2), 'najwiekszy blad m', blad.toFixed(4));
