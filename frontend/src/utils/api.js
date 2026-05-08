import axios from 'axios'

const BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export const api = axios.create({ baseURL: BASE })

export const searchCatalogue = (q) => api.get('/catalogue', { params: { q } }).then(r => r.data)
export const exportPdf = (data) =>
  api.post('/pdf', data, { responseType: 'blob' }).then(r => {
    const url = URL.createObjectURL(r.data)
    const a = document.createElement('a')
    a.href = url
    a.download = `${data.quote_number}.pdf`
    a.click()
    URL.revokeObjectURL(url)
  })
