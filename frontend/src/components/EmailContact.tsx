import { useId, useRef, useState, type ReactNode } from 'react'

export default function EmailContact({ address, children }: { address: string; children: ReactNode }) {
  const dialog = useRef<HTMLDialogElement>(null)
  const field = useRef<HTMLInputElement>(null)
  const [feedback, setFeedback] = useState('')
  const title = useId()

  async function copy() {
    try {
      await navigator.clipboard.writeText(address)
      setFeedback('Email address copied')
    } catch {
      field.current?.focus()
      field.current?.select()
      setFeedback('Address selected. Use Copy on your device.')
    }
  }

  return <>
    <button type="button" className="button" aria-haspopup="dialog" onClick={() => {
      setFeedback('')
      dialog.current?.showModal()
    }}>{children}</button>
    <dialog ref={dialog} aria-labelledby={title} className="contact-dialog"
      onClick={e => { if (e.target === e.currentTarget) dialog.current?.close() }}>
      <div>
        <header>
          <h2 id={title}>Email Hongkang Chu</h2>
          <button type="button" aria-label="Close" onClick={() => dialog.current?.close()}>×</button>
        </header>
        <input ref={field} aria-label="Email address" value={address} readOnly onClick={e => e.currentTarget.select()} />
        <div className="buttons">
          <button type="button" className="button" onClick={copy}>Copy address</button>
          <a className="button" href={'mailto:' + address}>Open mail app</a>
        </div>
        <p role="status">{feedback}</p>
      </div>
    </dialog>
  </>
}
