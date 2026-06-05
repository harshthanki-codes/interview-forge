import { useState } from 'react'
import { ChevronDown, ChevronUp, Copy, CheckCheck } from 'lucide-react'
import { Question } from '../lib/api'

interface Props {
  index: number
  question: Question
}

const TYPE_COLORS: Record<string, string> = {
  technical: '#3b82f6',
  behavioral: '#10b981',
  'system-design': '#f59e0b',
}

export function QuestionCard({ index, question }: Props) {
  const [expanded, setExpanded] = useState(false)
  const [copied, setCopied] = useState(false)

  const copy = async () => {
    await navigator.clipboard.writeText(question.question)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  return (
    <div className={`q-card ${expanded ? 'q-card--open' : ''}`}>
      <div className="q-card__header" onClick={() => setExpanded(e => !e)}>
        <span className="q-num">{String(index).padStart(2, '0')}</span>
        <span
          className="q-type"
          style={{ '--type-color': TYPE_COLORS[question.type] ?? '#6366f1' } as React.CSSProperties}
        >
          {question.type}
        </span>
        <p className="q-text">{question.question}</p>
        <div className="q-actions">
          <button
            className="icon-btn"
            onClick={e => { e.stopPropagation(); copy() }}
            title="Copy question"
          >
            {copied ? <CheckCheck size={14} /> : <Copy size={14} />}
          </button>
          {expanded ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
        </div>
      </div>

      {expanded && (
        <div className="q-card__body">
          <div className="q-section">
            <h4>What to look for</h4>
            <p>{question.expected_answer}</p>
          </div>

          {question.follow_ups.length > 0 && (
            <div className="q-section">
              <h4>Follow-ups</h4>
              <ul>
                {question.follow_ups.map((f, i) => <li key={i}>{f}</li>)}
              </ul>
            </div>
          )}

          <div className="q-tags">
            {question.tags.map(t => <span key={t} className="q-tag">{t}</span>)}
          </div>
        </div>
      )}
    </div>
  )
}
