const CACHE = "gypsy-princess-rescue-v4";
const FILES = ["./", "./index.html", "./style.css", "./manual.js", "./minigames.js", "./game.js", "./manifest.webmanifest", "../assets/audio/forest-ambience.ogg", "../assets/audio/forest-footsteps.ogg", "../assets/audio/cottage-door.ogg", "../assets/audio/dragon-roar.ogg"];
self.addEventListener("install", event => event.waitUntil(caches.open(CACHE).then(cache => cache.addAll(FILES))));
self.addEventListener("activate", event => event.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(key => key !== CACHE).map(key => caches.delete(key))))));
self.addEventListener("fetch", event => event.respondWith(caches.match(event.request).then(hit => hit || fetch(event.request))));
