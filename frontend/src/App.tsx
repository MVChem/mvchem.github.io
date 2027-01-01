import { lazy, Suspense, useCallback, useEffect, useState } from 'react'
import Lightbox, { type Zoom } from './components/Lightbox'
import { DocumentNode } from './components/ReferenceDocument'
import VisitorMap from './components/VisitorMap'
import type { ReferenceSite } from './reference-types'

const LEGACY_REDIRECTS: Record<string, { route: string; path: string; hash?: string }> = {
  '/demo': { route: '/projects/vertebrae', path: '/projects/vertebrae/' },
  '/about': { route: '/', path: '/' },
  '/researches': { route: '/', path: '/', hash: '#research' },
  '/publications': { route: '/', path: '/', hash: '#publications' },
  '/projects': { route: '/', path: '/', hash: '#projects' },
}

const normalizePath = (pathname: string) => pathname.replace(/\/$/, '') || '/'
const readRoute = () => {
  const path = normalizePath(location.pathname)
  return LEGACY_REDIRECTS[path]?.route ?? path
}
const VertebraeDemo = lazy(() => import('./demo/VertebraeDemo'))

export default function App() {
  const [site, setSite] = useState<ReferenceSite | null>(null)
  const [route, setRoute] = useState(readRoute)
  const [error, setError] = useState(false)
  const [attempt, setAttempt] = useState(0)
  const [zoom, setZoom] = useState<Zoom | null>(null)
  const closeZoom = useCallback(() => setZoom(null), [])

  useEffect(() => {
    const legacy = LEGACY_REDIRECTS[normalizePath(location.pathname)]
    if (legacy) {
      history.replaceState(history.state, '', legacy.path + location.search + (location.hash || legacy.hash || ''))
    }
  }, [route])

  useEffect(() => {
    const controller = new AbortController()
    setError(false)
    fetch(`/api/reference.${import.meta.env.VITE_CONTENT_VERSION}.json`, { signal: controller.signal, cache: 'no-cache' }).then(async response => {
      if (!response.ok) throw new Error('Could not load page')
      setSite(await response.json())
    }).catch(error => { if (error.name !== 'AbortError') setError(true) })
    return () => controller.abort()
  }, [attempt])

  useEffect(() => {
    const pop = () => {
      setRoute(readRoute()); setZoom(null)
    }
    const click = (event: MouseEvent) => {
      if (event.defaultPrevented || event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return
      const anchor = (event.target as Element).closest<HTMLAnchorElement>('a[href]')
      if (anchor?.dataset.zoom !== undefined) {
        event.preventDefault()
        setZoom({ src: anchor.getAttribute('href')!, caption: anchor.dataset.caption ?? '',
          link: anchor.dataset.link, linkLabel: anchor.dataset.linkLabel, opener: anchor })
        return
      }
      if (!anchor || anchor.target || anchor.hasAttribute('download')) return
      const url = new URL(anchor.href), rawTarget = normalizePath(url.pathname)
      if (url.origin !== location.origin) return
      const legacy = LEGACY_REDIRECTS[rawTarget]
      const target = legacy?.route ?? rawTarget
      if (!site?.pages[target]) return
      event.preventDefault()
      const nextHash = url.hash || legacy?.hash || ''
      const nextUrl = (legacy ? legacy.path : url.pathname) + url.search + nextHash
      const same = target === route
      history.pushState({}, '', nextUrl)
      setRoute(target); setZoom(null)
      if (same && nextHash) document.getElementById(decodeURIComponent(nextHash.slice(1)))?.scrollIntoView()
      else if (same) window.scrollTo(0, 0)
    }
    window.addEventListener('popstate', pop); document.addEventListener('click', click)
    return () => { window.removeEventListener('popstate', pop); document.removeEventListener('click', click) }
  }, [site, route])

  useEffect(() => {
    if (!site) return
    const hash = location.hash.slice(1)
    const frame = requestAnimationFrame(() => {
      if (hash) document.getElementById(decodeURIComponent(hash))?.scrollIntoView()
      else window.scrollTo(0, 0)
    })
    return () => cancelAnimationFrame(frame)
  }, [route, site])

  if (!site) return <div className="load-state" role={error ? 'alert' : 'status'}><h1>Hongkang Chu</h1><p>{error ? 'The page could not load.' : 'Loading…'}</p>{error && <button className="button" onClick={() => setAttempt(n => n + 1)}>Try again</button>}</div>
  if (route === '/projects/vertebrae') return <Suspense fallback={<div className="load-state" role="status">Loading Vertebrae Study…</div>}><VertebraeDemo /></Suspense>
  const current = site.pages[route] ? route : '/', home = current === '/'
  const content = site.pages[current]
  return <>
    <a className="skip-link" href="#main">Skip to content</a>
    <div className="container">
      <DocumentNode key={current} node={content}>{home && <VisitorMap />}</DocumentNode>
    </div>
    <footer className="site-footer"><div className="container">
      <DocumentNode node={site.profile} />
      <p className="site-footer__meta">© {new Date().getFullYear()} {site.name} · {site.institution}</p>
    </div></footer>
    {zoom && <Lightbox zoom={zoom} onClose={closeZoom} />}
  </>
}
