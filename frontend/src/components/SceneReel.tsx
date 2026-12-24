import { useRef, useState } from 'react'
import { flushSync } from 'react-dom'
import type { ElementNode } from '../reference-types'

export default function SceneReel({ clips }: { clips: ElementNode[] }) {
  const [selected, setSelected] = useState(0)
  const player = useRef<HTMLVideoElement>(null)
  const current = clips[selected].attrs
  function choose(index: number) {
    const video = player.current
    if (!video) return
    // Commit src once before play(), while the click still grants playback permission.
    if (selected !== index) flushSync(() => setSelected(index))
    void video.play().catch(() => { /* Native play controls remain available. */ })
  }
  return <div className="reel">
    <video ref={player} controls playsInline preload="none" src={current.src} poster={current.poster}
      aria-label={current['aria-label']} width={Number(current.width)} height={Number(current.height)}>
      <a href={current.src}>Open video</a>
    </video>
    <div className="reel__choices" role="group" aria-label="Open-world videos">
      {clips.map(({ attrs }, i) => <button type="button" key={attrs.src} aria-pressed={i === selected}
        aria-label={'Play ' + attrs['aria-label']} onClick={() => choose(i)}>
        <img src={attrs.poster} alt="" width="160" height="90" loading="lazy" />
        <span>{attrs['aria-label']}<small><svg width="9" height="10" viewBox="0 0 9 10" aria-hidden="true"><path d="M1 1L8 5L1 9Z" fill="currentColor" /></svg>{attrs['data-duration']}</small></span>
      </button>)}
    </div>
    <p aria-live="polite">{current['data-caption']}</p>
  </div>
}
