// Review viewer. Loads every GLB listed in models.json and shows it with two finishes.
//
// Finish convention (written down in viewer/README.md): any mesh or material whose
// name contains "mirror", "bar" or "polish" is shown as mirror polish. Everything
// else is the brushed body.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { toCreasedNormals } from 'three/addons/utils/BufferGeometryUtils.js';
import { OrbitControls } from 'three/addons/OrbitControls.js';

const MM = 1000; // GLB is in metres; the scene works in millimetres.
const MIRROR_NAME = /mirror|bar|polish/i;

const canvas = document.getElementById('stage');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: false });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(30, 1, 1, 5000);
const controls = new OrbitControls(camera, canvas);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.autoRotateSpeed = 1.6;

// ---- Lighting: a dark studio with a few bright panels, so mirror shows crisp reflections
function studioEnvironment() {
  const env = new THREE.Scene();
  const room = new THREE.Mesh(
    new THREE.SphereGeometry(50, 32, 16),
    new THREE.MeshBasicMaterial({ color: 0x2b2d33, side: THREE.BackSide })
  );
  env.add(room);
  const panel = (w, h, pos, intensity) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h),
      new THREE.MeshBasicMaterial({ color: new THREE.Color(intensity, intensity, intensity), side: THREE.DoubleSide }));
    m.position.set(...pos);
    m.lookAt(0, 0, 0);
    env.add(m);
  };
  panel(34, 18, [0, 38, 8], 8);      // overhead softbox
  panel(8, 30, [-38, 8, 14], 6);     // left strips
  panel(8, 30, [-30, 6, -26], 4);
  panel(8, 30, [38, 6, 10], 5);      // right strips
  panel(8, 30, [30, 6, -28], 4);
  panel(44, 5, [0, -6, -40], 3);     // low rear strip
  panel(22, 14, [0, 10, 42], 1.6);   // soft front fill
  // Dark gaps between the strips are what make polished faces read as polished.
  const pm = new THREE.PMREMGenerator(renderer);
  const tex = pm.fromScene(env, 0.02).texture;
  pm.dispose();
  return tex;
}
scene.environment = studioEnvironment();

const key = new THREE.DirectionalLight(0xffffff, 1.2);
key.position.set(40, 80, 60);
key.castShadow = true;
key.shadow.mapSize.set(1024, 1024);
scene.add(key);

const floor = new THREE.Mesh(new THREE.PlaneGeometry(1000, 1000), new THREE.ShadowMaterial({ opacity: 0.28 }));
floor.rotation.x = -Math.PI / 2;
floor.receiveShadow = true;
scene.add(floor);

// ---- Materials
const brushed = new THREE.MeshPhysicalMaterial({ name: 'brushed', color: 0xe4e5e8, metalness: 1, roughness: 0.45 });
const mirror = new THREE.MeshPhysicalMaterial({ name: 'mirror', color: 0xffffff, metalness: 1, roughness: 0.03 });

// ---- State
const $ = (id) => document.getElementById(id);
let manifest = { pieces: [] };
let current = null;      // {entry, root, parts: [{mesh, kind}], size, radius}
let finish = 'design';
const loader = new GLTFLoader();

function say(text) { const m = $('msg'); m.hidden = !text; m.textContent = text || ''; }

function applyFinish() {
  if (!current) return;
  for (const { mesh, kind } of current.parts) {
    const k = finish === 'brushed' ? 'body' : finish === 'mirror' ? 'bar' : kind;
    mesh.material = k === 'bar' ? mirror : brushed;
  }
  const note = $('finish-note');
  const hasBar = current.parts.some((p) => p.kind === 'bar');
  note.hidden = hasBar;
  note.textContent = hasBar ? '' :
    'This file has no separate bar surface, so "as designed" shows it all brushed. Name the bar mesh or material "bar" or "mirror" to see the two finishes.';
  for (const b of $('finish').children) b.classList.toggle('on', b.dataset.v === finish);
}

function frame(dir) {
  if (!current) return;
  const r = current.radius;
  const v = THREE.MathUtils.degToRad(camera.fov);
  const h = 2 * Math.atan(Math.tan(v / 2) * Math.min(camera.aspect, 1));
  const dist = (r / Math.sin(Math.min(v, h) / 2)) * 1.1;
  const d = new THREE.Vector3(...dir).normalize().multiplyScalar(dist);
  camera.position.copy(current.center).add(d);
  controls.target.copy(current.center);
  controls.minDistance = r * 0.8;
  controls.maxDistance = r * 12;
  controls.update();
}
// glTF is Y up, and the pipeline puts the front of a piece toward +Z.
const VIEWS = { front: [0, 0.02, 1], side: [1, 0.02, 0], top: [0, 1, 0.001], three: [0.85, 0.6, 1] };

async function show(entry, piece) {
  say('Loading…');
  let gltf;
  try {
    gltf = await loader.loadAsync(entry.glb);
  } catch (err) {
    say(`Could not load ${entry.glb}. If this is a Git LFS placeholder, run "git lfs pull".`);
    return;
  }
  say('');
  if (current) { scene.remove(current.root); current.root.traverse((o) => o.geometry?.dispose()); }
  const root = gltf.scene;
  root.scale.setScalar(MM);
  const parts = [];
  root.traverse((o) => {
    if (!o.isMesh) return;
    const matName = Array.isArray(o.material) ? '' : o.material?.name || '';
    const kind = MIRROR_NAME.test(o.name) || MIRROR_NAME.test(matName) ? 'bar' : 'body';
    o.castShadow = true;
    // Sharp edges stay sharp, curved faces stay smooth (the file's own normals are averaged across edges).
    o.geometry = toCreasedNormals(o.geometry, THREE.MathUtils.degToRad(35));
    parts.push({ mesh: o, kind });
  });
  scene.add(root);
  // Sit the piece on the floor, centred.
  const box = new THREE.Box3().setFromObject(root);
  const size = box.getSize(new THREE.Vector3());
  root.position.x -= (box.min.x + box.max.x) / 2;
  root.position.z -= (box.min.z + box.max.z) / 2;
  root.position.y -= box.min.y;
  box.setFromObject(root);
  floor.position.y = 0;
  const center = box.getCenter(new THREE.Vector3());
  const radius = box.getBoundingSphere(new THREE.Sphere()).radius;
  key.target.position.copy(center); scene.add(key.target);
  const s = radius * 1.6;
  Object.assign(key.shadow.camera, { left: -s, right: s, top: s, bottom: -s, near: 1, far: radius * 12 });
  key.shadow.camera.updateProjectionMatrix();
  floor.scale.setScalar(1);
  current = { entry, piece, root, parts, size, center, radius };
  $('piece').textContent = piece.replace(/^_/, '');
  $('variant').textContent = entry.name;
  const w = entry.weight;
  $('stats').innerHTML =
    `${size.x.toFixed(1)} × ${size.z.toFixed(1)} × ${size.y.toFixed(1)} mm` +
    (w ? `<br><b>${w.weight_g.toFixed(2)} g</b> in 925${w.hallmark_required ? ' · hallmark' : ''}` +
         (w.design_language_version ? ` · language ${w.design_language_version}` : '') : '<br>no weight file');
  applyFinish();
  frame(VIEWS.three);
  document.body.classList.remove('open');
  $('menu').setAttribute('aria-expanded', 'false');
  for (const b of document.querySelectorAll('.item')) b.classList.toggle('on', b.dataset.glb === entry.glb);
  history.replaceState(null, '', '#' + encodeURIComponent(entry.glb));
}

function buildList() {
  const list = $('list');
  list.textContent = '';
  const total = manifest.pieces.reduce((n, p) => n + p.variants.length, 0);
  $('empty').hidden = total > 0;
  for (const p of manifest.pieces) {
    const wrap = document.createElement('div'); wrap.className = 'piece';
    const h = document.createElement('div'); h.className = 'piece-name'; h.textContent = p.piece.replace(/^_/, '') + (p.piece.startsWith('_') ? ' (test)' : '');
    wrap.append(h);
    for (const v of p.variants) {
      const b = document.createElement('button'); b.className = 'item'; b.dataset.glb = v.glb;
      const n = document.createElement('span'); n.textContent = v.name;
      b.append(n);
      if (v.weight) { const g = document.createElement('small'); g.textContent = v.weight.weight_g.toFixed(1) + ' g'; b.append(g); }
      b.onclick = () => show(v, p.piece);
      wrap.append(b);
    }
    list.append(wrap);
  }
}

// ---- Controls
$('finish').onclick = (e) => { if (e.target.dataset.v) { finish = e.target.dataset.v; applyFinish(); } };
$('views').onclick = (e) => { if (e.target.dataset.v) { controls.autoRotate = false; $('spin').classList.remove('on'); frame(VIEWS[e.target.dataset.v]); } };
$('spin').onclick = () => { controls.autoRotate = !controls.autoRotate; $('spin').classList.toggle('on', controls.autoRotate); };
$('reset').onclick = () => frame(VIEWS.three);
$('menu').onclick = () => { const o = document.body.classList.toggle('open'); $('menu').setAttribute('aria-expanded', o); };
function setTheme(t) {
  document.documentElement.dataset.theme = t;
  scene.background = new THREE.Color(t === 'light' ? 0xe9eaec : 0x0e0f11);
  floor.material.opacity = t === 'light' ? 0.18 : 0.4;
  try { localStorage.setItem('viewer-theme', t); } catch {}
}
$('bg').onclick = () => setTheme(document.documentElement.dataset.theme === 'light' ? 'dark' : 'light');
controls.autoRotate = true; $('spin').classList.add('on');
canvas.addEventListener('pointerdown', () => { controls.autoRotate = false; $('spin').classList.remove('on'); });

function resize() {
  const w = innerWidth, h = innerHeight;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  // On a tall phone screen, widen the field so a wide piece still fits.
  camera.fov = w / h < 0.8 ? 42 : 30;
  // Keep the piece clear of the side panel on a wide screen.
  if (w > 760) camera.setViewOffset(w, h, -156, 0, w, h); else camera.clearViewOffset();
  camera.updateProjectionMatrix();
  if (current) frame(camera.position.clone().sub(controls.target).toArray());
}
addEventListener('resize', resize);

renderer.setAnimationLoop(() => { controls.update(); renderer.render(scene, camera); });

// ---- Start
let theme = 'dark';
try { theme = localStorage.getItem('viewer-theme') || 'dark'; } catch {}
setTheme(theme);
resize();

try {
  manifest = await (await fetch('models.json', { cache: 'no-store' })).json();
} catch {
  say('Could not read models.json. Start the viewer with "python tools/viewer.py" rather than opening the file directly.');
}
buildList();
const all = manifest.pieces.flatMap((p) => p.variants.map((v) => [v, p.piece]));
const wanted = decodeURIComponent(location.hash.slice(1));
const first = all.find(([v]) => v.glb === wanted) || all.find(([, p]) => !p.startsWith('_')) || all[0];
if (first) show(first[0], first[1]);
else if (!$('msg').textContent) say('');
