const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1"

interface TokenStore {
  access_token: string | null
  refresh_token: string | null
}

let tokens: TokenStore = {
  access_token: null,
  refresh_token: null,
}

export function setTokens(access: string, refresh: string) {
  tokens.access_token = access
  tokens.refresh_token = refresh
  if (typeof window !== "undefined") {
    localStorage.setItem("access_token", access)
    localStorage.setItem("refresh_token", refresh)
  }
}

export function loadTokens() {
  if (typeof window !== "undefined") {
    tokens.access_token = localStorage.getItem("access_token")
    tokens.refresh_token = localStorage.getItem("refresh_token")
  }
}

export function clearTokens() {
  tokens.access_token = null
  tokens.refresh_token = null
  if (typeof window !== "undefined") {
    localStorage.removeItem("access_token")
    localStorage.removeItem("refresh_token")
  }
}

export function getAccessToken() {
  if (!tokens.access_token && typeof window !== "undefined") {
    tokens.access_token = localStorage.getItem("access_token")
  }
  return tokens.access_token
}

async function refreshAccessToken(): Promise<boolean> {
  const refresh = tokens.refresh_token || (typeof window !== "undefined" && localStorage.getItem("refresh_token"))
  if (!refresh) return false

  try {
    const res = await fetch(`${API_BASE}/auth/refresh`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh_token: refresh }),
    })
    if (!res.ok) return false
    const data = await res.json()
    setTokens(data.access_token, data.refresh_token)
    return true
  } catch {
    return false
  }
}

export async function apiClient<T>(
  endpoint: string,
  options: RequestInit = {},
): Promise<T> {
  loadTokens()
  const accessToken = getAccessToken()

  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string>),
  }

  if (accessToken) {
    headers["Authorization"] = `Bearer ${accessToken}`
  }

  let res = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers,
  })

  if (res.status === 401 && accessToken) {
    const refreshed = await refreshAccessToken()
    if (refreshed) {
      headers["Authorization"] = `Bearer ${getAccessToken()}`
      res = await fetch(`${API_BASE}${endpoint}`, {
        ...options,
        headers,
      })
    } else {
      clearTokens()
      if (typeof window !== "undefined") {
        window.location.href = "/login"
      }
      throw new Error("Session expired")
    }
  }

  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(error.detail || "API request failed")
  }

  return res.json()
}

export const auth = {
  login: (email: string, password: string) =>
    apiClient<{ access_token: string; refresh_token: string }>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    }),

  register: (name: string, email: string, password: string) =>
    apiClient<{ access_token: string; refresh_token: string }>("/auth/register", {
      method: "POST",
      body: JSON.stringify({ name, email, password }),
    }),

  me: () =>
    apiClient<{
      id: string
      email: string
      name: string
      is_verified: boolean
      target_exam: string | null
      test_date: string | null
      weekly_hours: number | null
    }>("/auth/me"),

  updateProfile: (data: {
    name?: string
    target_exam?: string
    test_date?: string
    weekly_hours?: number
  }) =>
    apiClient<{
      id: string
      email: string
      name: string
      target_exam: string | null
      test_date: string | null
      weekly_hours: number | null
    }>("/auth/profile", {
      method: "PATCH",
      body: JSON.stringify(data),
    }),
}

export const predictor = {
  readiness: () =>
    apiClient<{
      exam: string | null
      has_data: boolean
      total_attempts: number
      prediction?: {
        pass_probability?: number
        predicted_score?: number
        confidence_interval: [number, number]
        questions_needed: number
        weak_areas: string[]
      }
    }>("/predictor/readiness"),

  validate: (data: { exam: string; score: number; date_taken: string }) =>
    apiClient<{ detail: string }>("/predictor/validate", {
      method: "POST",
      body: JSON.stringify(data),
    }),
}

export const study = {
  pomodoro: {
    start: (focus_minutes: number = 25, break_minutes: number = 5) =>
      apiClient<{ id: string; focus_minutes: number; break_minutes: number; started_at: string }>("/study/pomodoro/start", {
        method: "POST",
        body: JSON.stringify({ focus_minutes, break_minutes }),
      }),

    complete: (session_id: string) =>
      apiClient<{ id: string; completed_pomodoros: number; total_focus_minutes: number }>("/study/pomodoro/complete", {
        method: "POST",
        body: JSON.stringify({ session_id }),
      }),

    end: (session_id: string) =>
      apiClient<{ id: string; completed_pomodoros: number; total_focus_minutes: number; ended_at: string | null }>("/study/pomodoro/end", {
        method: "POST",
        body: JSON.stringify({ session_id }),
      }),

    stats: () =>
      apiClient<{ streak: number; weekly: { daily: Record<string, { focus_minutes: number; sessions: number }>; total_focus_minutes: number } }>("/study/pomodoro/stats"),
  },

  mnemonics: {
    list: () =>
      apiClient<Array<{
        id: string
        title: string
        content: string
        system: string
        drawing_data: Record<string, unknown> | null
        created_at: string
        updated_at: string
      }>>("/study/mnemonics"),

    create: (data: { title: string; content: string; system: string; drawing_data?: Record<string, unknown> | null }) =>
      apiClient<{
        id: string
        title: string
        content: string
        system: string
        drawing_data: Record<string, unknown> | null
        created_at: string
        updated_at: string
      }>("/study/mnemonics", {
        method: "POST",
        body: JSON.stringify(data),
      }),

    update: (id: string, data: { title?: string; content?: string; system?: string; drawing_data?: Record<string, unknown> | null }) =>
      apiClient<{
        id: string
        title: string
        content: string
        system: string
        drawing_data: Record<string, unknown> | null
        created_at: string
        updated_at: string
      }>(`/study/mnemonics/${id}`, {
        method: "PUT",
        body: JSON.stringify(data),
      }),

    delete: (id: string) =>
      apiClient<void>(`/study/mnemonics/${id}`, { method: "DELETE" }),
  },
}

export const questions = {
  list: (params?: Record<string, string | number>) => {
    const query = params
      ? "?" + new URLSearchParams(
          Object.entries(params).map(([k, v]) => [k, String(v)])
        ).toString()
      : ""
    return apiClient<{
      items: any[]
      total: number
      limit: number
      offset: number
    }>(`/questions${query}`)
  },

  get: (id: string) => apiClient<any>(`/questions/${id}`),

  submit: (question_id: string, selected_option_id: string, time_spent_seconds?: number, mode?: string) =>
    apiClient<any>("/questions/submit", {
      method: "POST",
      body: JSON.stringify({ question_id, selected_option_id, time_spent_seconds, mode }),
    }),

  stats: () => apiClient<{ total_attempts: number; correct_answers: number; accuracy: number }>("/questions/stats/summary"),
}

export const cards = {
  due: (limit = 20) =>
    apiClient<any[]>(`/cards/due?limit=${limit}`),

  create: (data: { front_content: string; back_content: string; question_id?: string; source_type?: string }) =>
    apiClient<any>("/cards", {
      method: "POST",
      body: JSON.stringify(data),
    }),

  review: (cardId: string, rating: number, review_duration_ms?: number) =>
    apiClient<any>(`/cards/${cardId}/review`, {
      method: "POST",
      body: JSON.stringify({ rating, review_duration_ms }),
    }),

  stats: () =>
    apiClient<{
      total_cards: number
      cards_due_today: number
      cards_reviewed_today: number
      average_retention: number
      streak: number
    }>("/cards/stats"),

  exportAnki: () =>
    apiClient<{ cards: any[]; format_note: string }>("/cards/export/anki", {
      method: "POST",
    }),

  importAnki: (data: { cards: any[] }) =>
    apiClient<any[]>("/cards/import/anki", {
      method: "POST",
      body: JSON.stringify(data),
    }),
}

export const ccs = {
  listCases: () =>
    apiClient<{ items: any[]; total: number }>("/ccs/cases"),

  getCase: (id: string) =>
    apiClient<any>(`/ccs/cases/${id}`),

  startSession: (case_id: string) =>
    apiClient<any>("/ccs/sessions", {
      method: "POST",
      body: JSON.stringify({ case_id }),
    }),

  getSession: (id: string) =>
    apiClient<any>(`/ccs/sessions/${id}`),

  submitAction: (session_id: string, action_type: string, action_text: string) =>
    apiClient<any>(`/ccs/sessions/${session_id}/actions`, {
      method: "POST",
      body: JSON.stringify({ action_type, action_text }),
    }),

  advanceTime: (session_id: string, minutes: number) =>
    apiClient<{
      simulated_time_minutes: number
      new_results: any[]
      current_vitals: Record<string, number | string>
      status: string
    }>(`/ccs/sessions/${session_id}/advance`, {
      method: "POST",
      body: JSON.stringify({ minutes }),
    }),

  completeCase: (session_id: string) =>
    apiClient<any>(`/ccs/sessions/${session_id}/complete`, {
      method: "POST",
    }),
}

export const courseware = {
  topics: () =>
    apiClient<Array<{ topic: string; label: string; article_count: number }>>("/courseware/topics"),

  articles: (params?: Record<string, string | number>) => {
    const query = params
      ? "?" + new URLSearchParams(
          Object.entries(params).map(([k, v]) => [k, String(v)])
        ).toString()
      : ""
    return apiClient<{
      items: any[]
      total: number
      limit: number
      offset: number
    }>(`/courseware/articles${query}`)
  },

  getArticle: (id: string) =>
    apiClient<any>(`/courseware/articles/${id}`),

  summary: (topic: string) =>
    apiClient<any[]>(`/courseware/summary/${topic}`),

  search: (q: string) =>
    apiClient<any[]>(`/courseware/search?q=${encodeURIComponent(q)}`),
}

export const subscription = {
  plans: () =>
    apiClient<Array<{
      tier: string; label: string; price_monthly: number; price_yearly: number
      description: string; features: string[]; highlighted: boolean
    }>>("/subscription/plans"),

  my: () =>
    apiClient<{
      id: string; user_id: string; tier: string; is_active: boolean
      current_period_start: string | null; current_period_end: string | null
      canceled_at: string | null; created_at: string
    }>("/subscription/my"),

  create: (tier: string) =>
    apiClient<any>("/subscription/create", {
      method: "POST",
      body: JSON.stringify({ tier }),
    }),

  cancel: () =>
    apiClient<any>("/subscription/cancel", {
      method: "POST",
    }),

  checkFeature: (featureKey: string) =>
    apiClient<{ feature: string; has_access: boolean }>(`/subscription/features/${featureKey}`),

  getTier: () =>
    apiClient<{ tier: string }>("/subscription/tier"),
}

export const weakness = {
  analysis: () =>
    apiClient<{
      weaknesses: Array<{
        system: string
        discipline: string
        accuracy: number
        questions_attempted: number
        gap_score: number
      }>
      overall_accuracy: number
    }>("/weakness/analysis"),

  generateCards: (limit = 20) =>
    apiClient<{ cards_created: number; cards: any[] }>(`/weakness/generate-cards?limit=${limit}`, {
      method: "POST",
      body: JSON.stringify({}),
    }),

  heatmap: () =>
    apiClient<{
      systems: string[]
      disciplines: string[]
      cells: Array<{
        system: string
        discipline: string
        accuracy: number | null
        questions_attempted: number
        color: string
      }>
    }>("/weakness/heatmap"),
}

export const ai = {
  explain: (questionId: string, userAnswer?: string) =>
    apiClient<{
      question_id: string
      stem: string
      correct_answer: string
      correct_rationale: string
      distractors_rationale: Record<string, { text: string; is_correct: boolean; rationale: string }>
      educational_objective: string
      major_takeaway: string
      references: Record<string, unknown> | null
      confidence: string
      selected_label?: string
      selected_text?: string
      was_correct?: boolean
    }>(`/ai/explain/${questionId}`, {
      method: "POST",
      body: JSON.stringify({ user_answer: userAnswer }),
    }),

  query: (query: string, context_question_ids?: string[]) =>
    apiClient<{
      response: string
      citations: Array<{ question_id: string; question_stem: string; source: string }>
      confidence: string
      interaction_id: string
    }>("/ai/query", {
      method: "POST",
      body: JSON.stringify({ query, context_question_ids }),
    }),

  summarize: (topic: string, system?: string) =>
    apiClient<{
      topic: string
      summary: string
      key_points: string[]
      confidence: string
    }>("/ai/summarize", {
      method: "POST",
      body: JSON.stringify({ topic, system }),
    }),

  flag: (responseId: string, issueType: string) =>
    apiClient<{ detail: string }>("/ai/flag", {
      method: "POST",
      body: JSON.stringify({ response_id: responseId, issue_type: issueType }),
    }),

  evalMetrics: () =>
    apiClient<{
      total_evaluations: number
      average_accuracy: number
      by_question: Array<{ id: string; question_id: string; accuracy_score: number; created_at: string }>
    }>("/ai/eval/metrics"),

  history: (limit = 20) =>
    apiClient<{
      interactions: Array<{
        id: string
        interaction_type: string
        query: string | null
        response: string
        confidence: string | null
        user_rating: number | null
        created_at: string
      }>
    }>(`/ai/history?limit=${limit}`),
}

export const dss = {
  plan: () =>
    apiClient<{
      id: string
      week_start: string
      total_hours: number
      days: Array<{
        day: string
        date: string
        total_hours: number
        blocks: Array<{
          start_time: string
          end_time: string
          activity_type: string
          system: string | null
          duration_minutes: number
          description: string
        }>
      }>
    } | null>("/dss/plan"),

  generate: (weeklyHours: number, targetScore?: number) =>
    apiClient<{
      id: string
      week_start: string
      total_hours: number
      days: Array<{
        day: string
        date: string
        total_hours: number
        blocks: Array<{
          start_time: string
          end_time: string
          activity_type: string
          system: string | null
          duration_minutes: number
          description: string
        }>
      }>
    }>("/dss/plan/generate", {
      method: "POST",
      body: JSON.stringify({ weekly_hours: weeklyHours, target_score: targetScore }),
    }),

  adjust: (completedHours?: Record<string, number>) =>
    apiClient<{
      id: string
      week_start: string
      total_hours: number
      days: Array<{
        day: string
        date: string
        total_hours: number
        blocks: Array<{
          start_time: string
          end_time: string
          activity_type: string
          system: string | null
          duration_minutes: number
          description: string
        }>
      }>
    }>("/dss/plan/adjust", {
      method: "POST",
      body: JSON.stringify({ completed_hours: completedHours }),
    }),

  weekly: () =>
    apiClient<{
      week_start: string
      days: Array<{
        day: string
        date: string
        total_hours: number
        blocks: Array<{
          start_time: string
          end_time: string
          activity_type: string
          system: string | null
          duration_minutes: number
          description: string
        }>
      }>
      total_hours: number
      hours_remaining: number
      hours_completed: number
    }>("/dss/plan/weekly"),
}

export const analytics = {
  peerComparison: () =>
    apiClient<{
      exam: string
      comparisons: Array<{
        metric: string
        user_value: number
        peer_average: number
        percentile: number
        best: number
      }>
    }>("/analytics/peer-comparison"),

  trends: () =>
    apiClient<{
      weekly_trends: Array<{
        week: string
        accuracy: number
        predicted_score: number | null
        questions_done: number
      }>
      system_breakdown: Array<{
        system: string
        current_accuracy: number
        previous_accuracy: number
        change: number
      }>
      overall_accuracy: number
      total_questions_done: number
    }>("/analytics/trends"),
}
