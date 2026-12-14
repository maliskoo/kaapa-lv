// Photo fingerprints for kaapa's photo search.
// Every product photo is turned into 512 numbers by MobileCLIP-S0, an open image model. The visitor's browser runs
// the same model on their own photo (the photo never leaves their device) and compares the numbers.
// Output: data/vec.json (product ids, photo addresses) and data/vec.bin (512 signed bytes per product).
// Photos that were already done are reused, so a run only reads new or changed photos.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { AutoProcessor, CLIPVisionModelWithProjection, RawImage } from "@huggingface/transformers";

const ROOT = path.join(path.dirname(fileURLToPath(import.meta.url)), "..");
const DATA = path.join(ROOT, "data");
const MODEL = "Xenova/mobileclip_s0", DTYPE = "q8", DIM = 512;
const MINUTES = Number(process.env.EMBED_MINUTES || 22);
const deadline = Date.now() + MINUTES * 60e3;

const pj = JSON.parse(fs.readFileSync(path.join(DATA, "products.json"), "utf8"));
const photoOf = p => p.image || (p.offers.find(o => o.image) || {}).image || "";

let old = { ids: [], img: [] }, oldV = new Int8Array(0);
try {
  old = JSON.parse(fs.readFileSync(path.join(DATA, "vec.json"), "utf8"));
  oldV = new Int8Array(fs.readFileSync(path.join(DATA, "vec.bin")));
} catch { /* first run */ }
const cache = new Map();
if (old.model === MODEL && old.dim === DIM) old.ids.forEach((id, i) => cache.set(`${id}|${old.img[i]}`, oldV.slice(i * DIM, (i + 1) * DIM)));

// products sold by more shops first: they matter most if a run cannot do everything
const shops = p => new Set(p.offers.map(o => o.shop)).size;
const todo = pj.products.filter(p => p.offers.length && photoOf(p)).sort((a, b) => shops(b) - shops(a));

const proc = await AutoProcessor.from_pretrained(MODEL);
const model = await CLIPVisionModelWithProjection.from_pretrained(MODEL, { dtype: DTYPE });

async function fingerprint(url) {
  const img = await RawImage.fromURL(url);
  const out = await model(await proc(img));
  const e = out.image_embeds.data;
  let n = 0;
  for (const x of e) n += x * x;
  n = Math.sqrt(n) || 1;
  const q = new Int8Array(DIM);
  for (let k = 0; k < DIM; k++) q[k] = Math.max(-127, Math.min(127, Math.round((e[k] / n) * 127)));
  return q;
}

const ids = [], imgs = [], vecs = [];
let reused = 0, made = 0, failed = 0, late = 0;
for (let i = 0; i < todo.length; i++) {
  const p = todo[i], url = photoOf(p), key = `${p.id}|${url}`;
  if (cache.has(key)) { ids.push(p.id); imgs.push(url); vecs.push(cache.get(key)); reused++; continue; }
  if (Date.now() > deadline) { late++; continue; }
  try {
    const q = await Promise.race([fingerprint(url), new Promise((_, no) => setTimeout(() => no(new Error("timeout")), 30e3))]);
    ids.push(p.id); imgs.push(url); vecs.push(q); made++;
  } catch (e) {
    failed++;
    if (failed <= 5) console.log(`photo not read for ${p.id}: ${String(e.message || e).slice(0, 90)}`);
  }
}

const bin = new Int8Array(ids.length * DIM);
vecs.forEach((v, i) => bin.set(v, i * DIM));
fs.writeFileSync(path.join(DATA, "vec.bin"), Buffer.from(bin.buffer));
fs.writeFileSync(path.join(DATA, "vec.json"), JSON.stringify({ model: MODEL, dtype: DTYPE, dim: DIM, updated: pj.updated, ids, img: imgs }));
console.log(JSON.stringify({ products: todo.length, saved: ids.length, reused, made, failed, leftForNextRun: late }));
