import axios from 'axios'

const api = axios.create({ baseURL: '/api/v1' })

export interface GenerateRequest {
  role: string
  difficulty: 'easy' | 'medium' | 'hard'
  tech_stack?: string
  count: number
  focus_areas?: string[]
}

export interface Question {
  question: string
  type: string
  expected_answer: string
  follow_ups: string[]
  tags: string[]
}

export interface QuestionSet {
  id: string
  role: string
  difficulty: string
  tech_stack?: string
  questions: Question[]
  created_at: string
}

export const generateQuestions = (data: GenerateRequest) =>
  api.post<QuestionSet>('/questions/generate', data).then(r => r.data)

export const listSets = (role?: string) =>
  api.get<QuestionSet[]>('/questions/', { params: role ? { role } : {} }).then(r => r.data)
