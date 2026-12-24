import { useState, type ReactNode } from 'react'

/** Four recorded decisions with the same frame, goal and prior action. */
export default function FeedbackReplay({ decisions }: { decisions: ReactNode[] }) {
  const [motion, setMotion] = useState(true)
  const [contact, setContact] = useState(true)
  return <div className="feedback">
    <fieldset>
      <legend>Change the agent’s feedback</legend>
      <label><input type="checkbox" checked={motion} onChange={e => setMotion(e.target.checked)} /> Odometry</label>
      <label><input type="checkbox" checked={contact} onChange={e => setContact(e.target.checked)} /> Contact</label>
    </fieldset>
    <div className="feedback__decision" aria-live="polite" aria-atomic="true">
      {decisions[Number(motion) + 2 * Number(contact)]}
    </div>
  </div>
}
