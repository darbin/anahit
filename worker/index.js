// Serves files that tools/stage.mjs split to fit the 25 MiB per-asset limit,
// streaming the parts back-to-back as one response. Everything else is a static asset.
import split from '../dist/split.json'

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url)
    const entry = split[url.pathname]
    if (!entry) return env.ASSETS.fetch(request)
    if (request.method !== 'GET' && request.method !== 'HEAD')
      return new Response('Method not allowed', {status: 405, headers: {allow: 'GET, HEAD'}})

    const etag = `"${entry.etag}"`
    const headers = new Headers({
      'content-type': entry.type,
      'cache-control': 'public, max-age=3600, stale-while-revalidate=86400',
      etag,
    })
    if (request.headers.get('if-none-match') === etag) return new Response(null, {status: 304, headers})
    headers.set('content-length', String(entry.size))
    if (request.method === 'HEAD') return new Response(null, {headers})

    const {readable, writable} = new FixedLengthStream(entry.size)
    ctx.waitUntil((async () => {
      try {
        for (const part of entry.parts) {
          const response = await env.ASSETS.fetch(new Request(new URL(part, url)))
          if (!response.ok || !response.body) throw new Error(`missing ${part}: ${response.status}`)
          await response.body.pipeTo(writable, {preventClose: true})
        }
        await writable.close()
      } catch (error) {
        await writable.abort(error)
      }
    })())
    return new Response(readable, {headers})
  },
}
