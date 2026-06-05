import { useState } from 'react'
import { useMutation } from 'react-query'
import toast, { Toaster } from 'react-hot-toast'
import { generateQuestions, GenerateRequest, QuestionSet } from './lib/api'
import { GeneratorForm } from './components/GeneratorForm'
import { QuestionCard } from './components/QuestionCard'
import { Loader } from './components/Loader'

export default function App() {
  const [result, setResult] = useState<QuestionSet | null>(null)

  const mutation = useMutation(generateQuestions, {
    onSuccess: data => {
      setResult(data)
      toast.success(`${data.questions.length} questions generated`)
    },
    onError: () => toast.error('Generation failed — check your API key and try again'),
  })

  return (
    <div className="app">
      <Toaster position="top-right" />
      <header>
        <div className="logo-mark">IF</div>
        <h1>Interview Forge</h1>
        <p className="tagline">AI-powered technical interview questions — built to find talent, not test memory.</p>
      </header>

      <main>
        <GeneratorForm
          onSubmit={(req: GenerateRequest) => mutation.mutate(req)}
          loading={mutation.isLoading}
        />

        {mutation.isLoading && <Loader />}

        {result && !mutation.isLoading && (
          <section className="results">
            <div className="results-header">
              <span className="role-badge">{result.role}</span>
              <span className="diff-badge diff-badge--{result.difficulty}">{result.difficulty}</span>
              <span className="count-label">{result.questions.length} questions</span>
            </div>
            <div className="question-list">
              {result.questions.map((q, i) => (
                <QuestionCard key={i} index={i + 1} question={q} />
              ))}
            </div>
          </section>
        )}
      </main>
    </div>
  )
}
