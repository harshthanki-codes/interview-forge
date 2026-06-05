import { useState } from 'react'
import { GenerateRequest } from '../lib/api'
import { Zap } from 'lucide-react'

const ROLES = [
  'Senior Backend Engineer',
  'Frontend Engineer',
  'Full Stack Engineer',
  'ML Engineer',
  'Data Scientist',
  'DevOps / Platform Engineer',
  'Engineering Manager',
  'Product Manager',
]

interface Props {
  onSubmit: (req: GenerateRequest) => void
  loading: boolean
}

export function GeneratorForm({ onSubmit, loading }: Props) {
  const [role, setRole] = useState('')
  const [customRole, setCustomRole] = useState('')
  const [difficulty, setDifficulty] = useState<'easy' | 'medium' | 'hard'>('medium')
  const [techStack, setTechStack] = useState('')
  const [count, setCount] = useState(10)
  const [focusInput, setFocusInput] = useState('')
  const [focusAreas, setFocusAreas] = useState<string[]>([])

  const addFocus = () => {
    const trimmed = focusInput.trim()
    if (trimmed && !focusAreas.includes(trimmed)) {
      setFocusAreas(prev => [...prev, trimmed])
      setFocusInput('')
    }
  }

  const handleSubmit = () => {
    const finalRole = role === '__custom__' ? customRole : role
    if (!finalRole) return toast_noop('Select a role')
    onSubmit({
      role: finalRole,
      difficulty,
      tech_stack: techStack || undefined,
      count,
      focus_areas: focusAreas.length ? focusAreas : undefined,
    })
  }

  return (
    <div className="form-card">
      <div className="form-grid">
        <div className="field">
          <label>Role</label>
          <select value={role} onChange={e => setRole(e.target.value)}>
            <option value="">— select —</option>
            {ROLES.map(r => <option key={r} value={r}>{r}</option>)}
            <option value="__custom__">Custom...</option>
          </select>
          {role === '__custom__' && (
            <input
              className="mt-2"
              placeholder="e.g. Staff Infrastructure Engineer"
              value={customRole}
              onChange={e => setCustomRole(e.target.value)}
            />
          )}
        </div>

        <div className="field">
          <label>Difficulty</label>
          <div className="diff-toggle">
            {(['easy', 'medium', 'hard'] as const).map(d => (
              <button
                key={d}
                className={`diff-btn ${difficulty === d ? 'active' : ''} diff-btn--${d}`}
                onClick={() => setDifficulty(d)}
              >
                {d}
              </button>
            ))}
          </div>
        </div>

        <div className="field">
          <label>Tech Stack <span className="optional">(optional)</span></label>
          <input
            placeholder="Python, FastAPI, PostgreSQL, Redis"
            value={techStack}
            onChange={e => setTechStack(e.target.value)}
          />
        </div>

        <div className="field">
          <label>Question Count</label>
          <div className="count-control">
            <button onClick={() => setCount(c => Math.max(3, c - 1))}>−</button>
            <span>{count}</span>
            <button onClick={() => setCount(c => Math.min(20, c + 1))}>+</button>
          </div>
        </div>

        <div className="field field--full">
          <label>Focus Areas <span className="optional">(optional)</span></label>
          <div className="tag-input">
            <input
              placeholder="system design, databases, concurrency..."
              value={focusInput}
              onChange={e => setFocusInput(e.target.value)}
              onKeyDown={e => e.key === 'Enter' && addFocus()}
            />
            <button onClick={addFocus}>Add</button>
          </div>
          {focusAreas.length > 0 && (
            <div className="tags">
              {focusAreas.map(f => (
                <span key={f} className="tag" onClick={() => setFocusAreas(a => a.filter(x => x !== f))}>
                  {f} ×
                </span>
              ))}
            </div>
          )}
        </div>
      </div>

      <button className="generate-btn" onClick={handleSubmit} disabled={loading || !role}>
        <Zap size={16} />
        {loading ? 'Generating...' : 'Generate Questions'}
      </button>
    </div>
  )
}

// tiny helper to avoid importing toast here
function toast_noop(msg: string) { console.warn(msg) }
