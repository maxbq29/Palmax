const BASE = import.meta.env.VITE_API_URL || ''
const LLAVE = 'palmax_token'

export const getToken = () => localStorage.getItem(LLAVE)
export const setToken = (t) => (t ? localStorage.setItem(LLAVE, t) : localStorage.removeItem(LLAVE))

function mensajeError(json, status) {
  if (!json) return `Error ${status}`
  if (typeof json.detail === 'string') return json.detail
  if (Array.isArray(json.detail)) {
    return json.detail.map((d) => `${(d.loc || []).filter((x) => x !== 'body').join('.')}: ${d.msg}`).join(' | ')
  }
  return `Error ${status}`
}

export async function api(path, { method = 'GET', body, form, raw } = {}) {
  const headers = {}
  const token = getToken()
  if (token) headers.Authorization = `Bearer ${token}`
  let payload
  if (form) payload = form
  else if (body !== undefined) {
    headers['Content-Type'] = 'application/json'
    payload = JSON.stringify(body)
  }
  const res = await fetch(BASE + path, { method, headers, body: payload })
  if (res.status === 401 && !path.startsWith('/api/auth/login')) {
    setToken(null)
    window.dispatchEvent(new Event('palmax:logout'))
  }
  if (!res.ok) {
    let json = null
    try { json = await res.json() } catch { /* sin cuerpo */ }
    throw new Error(mensajeError(json, res.status))
  }
  if (raw) return res
  const ct = res.headers.get('content-type') || ''
  return ct.includes('json') ? res.json() : res.text()
}

export async function descargar(path, nombre) {
  const res = await api(path, { raw: true })
  const blob = await res.blob()
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = nombre || 'archivo'
  a.click()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}

export function qs(params) {
  const p = Object.entries(params).filter(([, v]) => v !== undefined && v !== null && v !== '')
  return p.length ? '?' + new URLSearchParams(p).toString() : ''
}
