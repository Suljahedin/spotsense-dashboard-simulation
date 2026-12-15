// Types mirror the backend schemas in backend/app/models.py.
export type SpotStatus = 'free' | 'occupied'

export interface Spot {
  id: number
  label: string
  status: SpotStatus
}

export interface SpotCreate {
  label: string
  status?: SpotStatus
}

export type SpotUpdate = Partial<SpotCreate>

// Same label rules as the backend (backend/app/models.py), checked in forms for a friendlier message.
// Returns an error message, or '' when the (already trimmed) label is valid.
export function validateLabel(label: string): string {
  return /^[A-Za-z0-9-]{1,10}$/.test(label) ? '' : 'Use 1–10 letters, numbers or dashes, e.g. A-12.'
}

const API_URL: string = (import.meta.env.VITE_API_URL || 'http://localhost:8000').replace(/\/$/, '')

export class ApiError extends Error {
  status: number // 0 means the request never reached the server

  constructor(message: string, status: number) {
    super(message)
    this.status = status
  }
}

// FastAPI returns { detail: "text" } for HTTP errors and { detail: [{ msg }] } for validation errors.
async function errorMessage(response: Response): Promise<string> {
  try {
    const { detail } = await response.json()
    if (typeof detail === 'string') return detail
    if (Array.isArray(detail) && detail[0]?.msg) return detail[0].msg
  } catch {
    // Body was not JSON; fall through to the generic message.
  }
  return `Request failed (${response.status})`
}

async function request<T>(path: string, method = 'GET', body?: unknown): Promise<T> {
  let response: Response
  try {
    response = await fetch(`${API_URL}${path}`, {
      method,
      headers: body === undefined ? undefined : { 'Content-Type': 'application/json' },
      body: body === undefined ? undefined : JSON.stringify(body),
    })
  } catch {
    throw new ApiError('Cannot reach the API. Is the backend running?', 0)
  }

  if (!response.ok) throw new ApiError(await errorMessage(response), response.status)
  if (response.status === 204) return undefined as T
  return response.json()
}

export const getSpots = () => request<Spot[]>('/spots')
export const getSpot = (id: number) => request<Spot>(`/spots/${id}`)
export const createSpot = (data: SpotCreate) => request<Spot>('/spots', 'POST', data)
export const updateSpot = (id: number, data: SpotUpdate) => request<Spot>(`/spots/${id}`, 'PATCH', data)
export const deleteSpot = (id: number) => request<void>(`/spots/${id}`, 'DELETE')
export const simulateSensors = () => request<Spot[]>('/spots/simulate', 'POST')
