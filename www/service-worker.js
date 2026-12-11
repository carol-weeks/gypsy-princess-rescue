const CACHE = "gypsy-princess-rescue-v5";
const FILES = ["./", "./index.html", "./style.css", "./online.js", "./manual.js", "./minigames.js", "./game.js", "./manifest.webmanifest", "../assets/audio/forest-ambience.ogg", "../assets/audio/forest-footsteps.ogg", "../assets/audio/cottage-door.ogg", "../assets/audio/dragon-roar.ogg"];
self.addEventListener("install", event => event.waitUntil(caches.open(CACHE).then(cache => cache.addAll(FILES))));
self.addEventListener("activate", event => event.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(key => key !== CACHE).map(key => caches.delete(key))))));
self.addEventListener("fetch", event => {
  if (new URL(event.request.url).origin !== self.location.origin) return;
  event.respondWith(caches.match(event.request).then(hit => hit || fetch(event.request)));
});
