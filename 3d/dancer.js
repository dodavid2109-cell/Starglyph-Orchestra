/* The Music Box ballerina in 3D: a porcelain-lit figure on a gold pin that turns
   while the music plays and drifts slowly when it rests. Loaded only for the
   Music Box look; the drawn ballerina stays in place if WebGL is unavailable. */
import * as THREE from './three.module.min.js';
import { GLTFLoader } from './GLTFLoader.js';
import { MeshoptDecoder } from './meshopt_decoder.module.js';
import { RoomEnvironment } from './RoomEnvironment.js';

const models = {};
function loadModel(name){
  if (!models[name]){
    const l = new GLTFLoader(); l.setMeshoptDecoder(MeshoptDecoder);
    models[name] = l.loadAsync(new URL('./' + name + '.glb', import.meta.url).href).then(g => g.scene);
  }
  return models[name];
}
/* a soft room to reflect, so gold reads as gold */
function envFor(r){ const pm = new THREE.PMREMGenerator(r); const t = pm.fromScene(new RoomEnvironment(), .04).texture; pm.dispose(); return t; }

export function mount(host, isPlaying){
  if (host.querySelector('canvas.mb-3d')) return;
  const canvas = document.createElement('canvas'); canvas.className = 'mb-3d';
  let r;
  try { r = new THREE.WebGLRenderer({ canvas, alpha:true, antialias:true, powerPreference:'low-power' }); }
  catch (e){ return; }
  host.appendChild(canvas);
  r.outputColorSpace = THREE.SRGBColorSpace; r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.05;
  const scene = new THREE.Scene(); scene.environment = envFor(r); scene.environmentIntensity = .55;
  scene.add(new THREE.HemisphereLight(0xFFF4F6, 0x6E3A52, 1.2));
  const key = new THREE.DirectionalLight(0xFFF0DC, 2.4); key.position.set(1.4, 2.2, 2.6); scene.add(key);
  const rim = new THREE.DirectionalLight(0xF3B6C8, 1.6); rim.position.set(-2, 1.2, -2.2); scene.add(rim);
  const cam = new THREE.PerspectiveCamera(19, 1, .1, 20); cam.position.set(0, .62, 3.6); cam.lookAt(0, .5, 0);
  const spin = new THREE.Group(); scene.add(spin);
  const gold = new THREE.MeshStandardMaterial({ color:0xD9B46A, metalness:.85, roughness:.3 });
  const base = new THREE.Mesh(new THREE.CylinderGeometry(.13, .15, .035, 40), gold); base.position.y = -.02; spin.add(base);

  loadModel('ballerina').then(m => {
    const d = m.clone(true);
    const box = new THREE.Box3().setFromObject(d), h = box.max.y - box.min.y;
    d.scale.setScalar(1 / h); d.position.y = -box.min.y / h;
    d.traverse(o => { if (o.isMesh){ o.material = o.material.clone(); o.material.roughness = .45; } });
    spin.add(d); host.classList.add('ready');
  }).catch(() => { canvas.remove(); r.dispose(); });

  let ang = .5, vel = .25, last = performance.now();
  function frame(now){
    if (!host.isConnected){ r.dispose(); return; }
    requestAnimationFrame(frame);
    if (document.hidden) { last = now; return; }
    const dt = Math.min(.1, (now - last) / 1000); last = now;
    const w = host.clientWidth, hh = host.clientHeight, dpr = Math.min(2, window.devicePixelRatio || 1);
    if (!w || !hh) return;
    if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(hh * dpr)){
      r.setPixelRatio(dpr); r.setSize(w, hh, false); cam.aspect = w / hh;
      /* fit the figure's height, whatever the box's shape */
      cam.fov = 19 * Math.max(1, .42 / cam.aspect); cam.updateProjectionMatrix();
    }
    const target = isPlaying() ? Math.PI * 2 / 2.2 : .25;
    vel += (target - vel) * Math.min(1, dt * 1.8); ang += vel * dt;
    spin.rotation.y = ang;
    r.render(scene, cam);
  }
  requestAnimationFrame(frame);
}

/* The winder: the box's own wind-up key, standing on its shaft. It turns
   while the music plays, and rests at a slight angle when it stops.      */
export function mountKey(btn, isPlaying){
  if (btn.querySelector('canvas.mb-key3d')) return;
  const canvas = document.createElement('canvas'); canvas.className = 'mb-key3d'; canvas.setAttribute('aria-hidden', 'true');
  let r;
  try { r = new THREE.WebGLRenderer({ canvas, alpha:true, antialias:true, powerPreference:'low-power' }); }
  catch (e){ return; }
  btn.appendChild(canvas);
  r.outputColorSpace = THREE.SRGBColorSpace; r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.1;
  const scene = new THREE.Scene(); scene.environment = envFor(r); scene.environmentIntensity = 1;
  const key = new THREE.DirectionalLight(0xFFF0DC, 2.2); key.position.set(1.5, 2, 3); scene.add(key);
  scene.add(new THREE.HemisphereLight(0xFFF4F6, 0x6E3A52, .6));
  const cam = new THREE.PerspectiveCamera(24, 1, .1, 20); cam.position.set(0, .35, 3.2); cam.lookAt(0, 0, 0);
  const spin = new THREE.Group(); scene.add(spin);
  const gold = new THREE.MeshStandardMaterial({ color:0xE2BE72, metalness:1, roughness:.28 });
  loadModel('winder').then(m => {
    const k = m.clone(true);
    k.traverse(o => { if (o.isMesh) o.material = gold; });
    /* the shaft runs along x with the bow at +x: stand it up, bow on top */
    k.rotation.z = Math.PI / 2;
    const holder = new THREE.Group(); holder.add(k); holder.updateMatrixWorld(true);
    const box = new THREE.Box3().setFromObject(holder), size = box.getSize(new THREE.Vector3()), c = box.getCenter(new THREE.Vector3());
    k.position.sub(c); const sc = 1.25 / Math.max(size.x, size.y); holder.scale.setScalar(sc);
    spin.add(holder); btn.classList.add('key-ready');
  }).catch(() => { canvas.remove(); r.dispose(); });
  let ang = .45, vel = 0, last = performance.now();
  function frame(now){
    if (!btn.isConnected || !canvas.isConnected){ r.dispose(); return; }
    requestAnimationFrame(frame);
    if (document.hidden){ last = now; return; }
    const dt = Math.min(.1, (now - last) / 1000); last = now;
    const w = canvas.clientWidth, h = canvas.clientHeight, dpr = Math.min(2, window.devicePixelRatio || 1);
    if (!w || !h) return;
    if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)){ r.setPixelRatio(dpr); r.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); }
    const playingNow = isPlaying();
    const target = playingNow ? Math.PI * 2 / 1.6 : 0;
    vel += (target - vel) * Math.min(1, dt * 3); ang += vel * dt;
    /* at rest, ease back to a three-quarter view */
    if (!playingNow && Math.abs(vel) < .4){ const rest = Math.round((ang - .45) / Math.PI) * Math.PI + .45; ang += (rest - ang) * Math.min(1, dt * 4); }
    spin.rotation.y = ang;
    r.render(scene, cam);
  }
  requestAnimationFrame(frame);
}
