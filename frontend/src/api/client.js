// Every call to the backend goes through this file.
//
// The backend always sends errors as {"detail": "..."}; request() turns them
// into an ApiError with that message, so pages can show it directly.
// In development, Vite forwards /api/... to http://127.0.0.1:8000
// (see vite.config.js).

export class ApiError extends Error {
  constructor(message, status) {
    super(message)
    this.status = status // 0 = the server could not be reached
  }
}

const SERVER_DOWN = 'Cannot reach the server. Is the backend running? ' +
  'Start it with: uvicorn app.main:app --reload'

async function request(path, options = {}) {
  let response
  try {
    response = await fetch(`/api${path}`, options)
  } catch {
    throw new ApiError(SERVER_DOWN, 0)
  }

  // Not every response has a JSON body (e.g. when the backend is down, Vite
  // answers with an empty error), so a failed parse just gives null.
  const body = await response.json().catch(() => null)

  if (!response.ok) {
    if (body?.detail) throw new ApiError(body.detail, response.status)
    if (response.status >= 500) throw new ApiError(SERVER_DOWN, 0)
    throw new ApiError(`Request failed (${response.status})`, response.status)
  }
  return body
}

const ticker = (t) => encodeURIComponent(t)

export const api = {
  listCompanies: () => request('/companies'),
  getCompany: (t) => request(`/companies/${ticker(t)}`),
  getMetrics: (t) => request(`/companies/${ticker(t)}/metrics`),
  listResearch: (t) => request(`/companies/${ticker(t)}/research`),
  getResearch: (id) => request(`/research/${encodeURIComponent(id)}`),

  // News found by each company's latest analysis (no new web search).
  getCompanyNews: (t) => request(`/companies/${ticker(t)}/news`),
  listNews: () => request('/news'),

  // Market view: today's index levels and market news (searched at most every 6 hours).
  getMarket: () => request('/market'),
  refreshMarket: () => request('/market/refresh', { method: 'POST' }),

  // Analyses run as background jobs: start one, then follow its progress.
  startResearchJob: (t) => request(`/companies/${ticker(t)}/research/jobs`, { method: 'POST' }),
  getResearchJob: (id) => request(`/research/jobs/${encodeURIComponent(id)}`),
  getCurrentJob: (t) => request(`/companies/${ticker(t)}/research/job`),
}
