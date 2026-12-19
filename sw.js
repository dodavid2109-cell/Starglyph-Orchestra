/* Starglyph Orchestra service worker.
   The page and its small files: network first, so updates arrive at once,
   with the cached copy when offline. Instrument recordings: cached the first
   time they are played, then served from the cache. Fonts: cached too.     */
const VERSION = '6b1f14b61f';
const CORE = 'sgo-core-' + VERSION, SOUNDS = 'sgo-sounds-v1', FONTS = 'sgo-fonts-v1';
const CORE_FILES = ['./', 'index.html', 'manifest.webmanifest', 'icons/icon-192.png', 'icons/icon-512.png', 'icons/maskable-512.png', 'icons/apple-touch-icon.png'];
const ALL_SOUNDS = ["balafon.mp3", "banjo.mp3", "bassclar.mp3", "bassoon.mp3", "cello.mp3", "clarinet.mp3", "contrabass.mp3", "contrabsn.mp3", "coranglais.mp3", "dantranh.mp3", "flute.mp3", "glock.mp3", "guitar.mp3", "handchimes.mp3", "harmonica.mp3", "harp.mp3", "harpsi.mp3", "horn.mp3", "kalimba.mp3", "kit_cajon.mp3", "kit_congas.mp3", "kit_darbuka.mp3", "kit_djembe.mp3", "kit_dundun.mp3", "kit_hand.mp3", "kit_orch.mp3", "kit_shekere.mp3", "kit_studio.mp3", "kit_udu.mp3", "mandolin.mp3", "marimba.mp3", "mbira.mp3", "nyunga.mp3", "oboe.mp3", "ocarina.mp3", "piano.mp3", "pipeorgan.mp3", "pizz.mp3", "recorder.mp3", "rhodes.mp3", "sax.mp3", "talkingdrum.mp3", "tenorsax.mp3", "trombone.mp3", "trumpet.mp3", "tuba.mp3", "tubular.mp3", "upright.mp3", "vibes.mp3", "viola.mp3", "violin.mp3", "xylo.mp3"];
self.addEventListener('install', e => {
  e.waitUntil(caches.open(CORE).then(c => c.addAll(CORE_FILES)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k.startsWith('sgo-core-') && k !== CORE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});
async function networkFirst(req){
  const c = await caches.open(CORE);
  try {
    const res = await fetch(req);
    if (res && res.ok) c.put(req, res.clone());
    return res;
  } catch (err) {
    const hit = await c.match(req, { ignoreSearch:true }) || (req.mode === 'navigate' ? await c.match('index.html') : null);
    if (hit) return hit;
    throw err;
  }
}
async function cacheFirst(req, name){
  const c = await caches.open(name);
  const hit = await c.match(req);
  if (hit) return hit;
  const res = await fetch(req);
  if (res && (res.ok || res.type === 'opaque')) c.put(req, res.clone());
  return res;
}
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin === location.origin){
    if (url.pathname.includes('/smp/')) { e.respondWith(cacheFirst(req, SOUNDS)); return; }
    e.respondWith(networkFirst(req)); return;
  }
  if (url.hostname === 'fonts.googleapis.com' || url.hostname === 'fonts.gstatic.com') e.respondWith(cacheFirst(req, FONTS));
});
/* "Keep all sounds offline": fetch every recording into the cache */
self.addEventListener('message', e => {
  if (!e.data || e.data.type !== 'cache-all') return;
  const src = e.source;
  e.waitUntil((async () => {
    const c = await caches.open(SOUNDS); let done = 0, failed = 0;
    for (const f of ALL_SOUNDS){
      const u = new URL('smp/' + f, self.registration.scope).href;
      try { if (!(await c.match(u))){ const r = await fetch(u); if (r.ok) await c.put(u, r); else failed++; } } catch (_) { failed++; }
      done++; if (src) src.postMessage({ type:'cache-progress', done, total:ALL_SOUNDS.length });
    }
    if (src) src.postMessage({ type:'cache-done', failed });
  })());
});
