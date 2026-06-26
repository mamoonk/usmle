// @ts-nocheck

const CACHE_API = "usmle-api-v1"
const CACHE_STATIC = "usmle-static-v1"
const API_PATTERN = /^\/api\/v1\//

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_STATIC).then((cache) => {
      return cache.addAll(["/", "/dashboard", "/login", "/register"])
    })
  )
})

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((names) => {
      return Promise.all(
        names
          .filter((name) => name !== CACHE_API && name !== CACHE_STATIC)
          .map((name) => caches.delete(name))
      )
    })
  )
})

self.addEventListener("fetch", (event) => {
  const url = new URL(event.request.url)

  if (API_PATTERN.test(url.pathname)) {
    event.respondWith(networkFirst(event.request, CACHE_API))
  } else {
    event.respondWith(cacheFirst(event.request, CACHE_STATIC))
  }
})

async function networkFirst(request, cacheName) {
  try {
    const response = await fetch(request)
    const cache = await caches.open(cacheName)
    cache.put(request, response.clone())
    return response
  } catch {
    const cached = await caches.match(request)
    if (cached) return cached
    throw new Error("Offline")
  }
}

async function cacheFirst(request, cacheName) {
  const cached = await caches.match(request)
  if (cached) return cached

  try {
    const response = await fetch(request)
    const cache = await caches.open(cacheName)
    cache.put(request, response.clone())
    return response
  } catch {
    throw new Error("Offline")
  }
}
