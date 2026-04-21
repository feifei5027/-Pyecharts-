import axios from 'axios'

const http = axios.create({
  baseURL: import.meta.env.VITE_API_BASE || 'http://127.0.0.1:8003/api',
  timeout: 30000
})

http.interceptors.response.use(
  (resp) => resp,
  (error) => {
    return Promise.reject(error)
  }
)

export default http
