const BASE_URL = '/api'

// --- Auth helpers ---

export function getToken() {
  return localStorage.getItem('jwt_token')
}

export function getUser() {
  const raw = localStorage.getItem('current_user')
  return raw ? JSON.parse(raw) : null
}

export function logout() {
  localStorage.removeItem('jwt_token')
  localStorage.removeItem('current_user')
}

function authHeaders() {
  const token = getToken()
  const headers = { 'Content-Type': 'application/json' }
  if (token) headers['Authorization'] = `Bearer ${token}`
  return headers
}

/** The server no longer knows this token (expired, or the demo was reset): show the login again. */
function checkSession(res) {
  if (res.status === 401) { logout(); window.dispatchEvent(new Event('auth-change')) }
}

// --- Auth ---

export async function login(username, adminKey) {
  const res = await fetch(`${BASE_URL}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(adminKey ? { username, admin_key: adminKey } : { username }),
  })
  const json = await res.json()
  if (!res.ok) throw new Error(json.error || 'Login failed')

  localStorage.setItem('jwt_token', json.data.token)
  localStorage.setItem('current_user', JSON.stringify(json.data.user))
  return json.data
}

// --- Movies ---

export async function fetchMovies(filters = {}) {
  const params = new URLSearchParams()
  if (filters.genre) params.append('genre', filters.genre)
  if (filters.release_year) params.append('release_year', filters.release_year)

  const url = `${BASE_URL}/movies${params.toString() ? '?' + params.toString() : ''}`
  const res = await fetch(url)
  if (!res.ok) throw new Error('Could not load movies')
  return res.json()
}

export async function fetchMovie(id) {
  const res = await fetch(`${BASE_URL}/movies/${id}`)
  if (!res.ok) throw new Error('Movie not found')
  return res.json()
}

export async function createMovie(data) {
  const res = await fetch(`${BASE_URL}/movies`, {
    method: 'POST',
    headers: authHeaders(),
    body: JSON.stringify(data),
  })
  checkSession(res)
  const json = await res.json()
  if (!res.ok) throw new Error(json.error || 'Could not create the movie')
  return json
}

// --- Reviews ---

export async function fetchMovieReviews(movieId) {
  const res = await fetch(`${BASE_URL}/reviews/${movieId}`)
  if (!res.ok) throw new Error('Could not load reviews')
  return res.json()
}

export async function createReview(data) {
  const res = await fetch(`${BASE_URL}/reviews`, {
    method: 'POST',
    headers: authHeaders(),
    body: JSON.stringify(data),
  })
  checkSession(res)
  const json = await res.json()
  if (!res.ok) throw new Error(json.error || 'Could not add the review')
  return json
}

// --- Ratings ---

export async function createRating(data) {
  const res = await fetch(`${BASE_URL}/ratings`, {
    method: 'POST',
    headers: authHeaders(),
    body: JSON.stringify(data),
  })
  checkSession(res)
  const json = await res.json()
  if (!res.ok) throw new Error(json.error || 'Could not add the rating')
  return json
}
