const nf = (d) => new Intl.NumberFormat('es-MX', { minimumFractionDigits: d, maximumFractionDigits: d })
const n2 = nf(2)
const n4 = new Intl.NumberFormat('es-MX', { maximumFractionDigits: 4 })

export const dinero = (v) => (v === null || v === undefined || v === '' ? '' : n2.format(Number(v)))
export const cantidad = (v) => (v === null || v === undefined || v === '' ? '' : n4.format(Number(v)))
export const fecha = (v) => {
  if (!v) return ''
  const [a, m, d] = String(v).slice(0, 10).split('-')
  return `${d}/${m}/${a}`
}
export const fechaHora = (v) => (v ? `${fecha(v)} ${String(v).slice(11, 16)}` : '')
export const hoy = () => new Date().toLocaleDateString('sv-SE')
export const redondear = (v, d = 2) => Math.round((Number(v) + Number.EPSILON) * 10 ** d) / 10 ** d
