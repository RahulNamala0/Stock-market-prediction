import axios from 'axios'

const api = axios.create({ baseURL: '/api', timeout: 120000 })

export async function fetchStock(ticker, period = '1y', interval = '1d') {
  const { data } = await api.get(`/stock/${ticker}`, { params: { period, interval } })
  return data
}

export async function fetchPrediction(ticker, horizon = '1yr') {
  const { data } = await api.get(`/predict/${ticker}`, { params: { horizon } })
  return data
}

export async function fetchTopPerformers() {
  const { data } = await api.get('/top-performers')
  return data
}

export async function fetchMarketBanner() {
  const { data } = await api.get('/market-banner')
  return data
}

export async function fetchRecommendations(accountType = 'individual') {
  const { data } = await api.get('/recommendations', { params: { account: accountType } })
  return data
}

export async function fetchTopETFs() {
  const { data } = await api.get('/top-etfs')
  return data
}

export async function fetchAllocation(amount, accountType = 'individual', positions = 0) {
  const { data } = await api.get('/allocate', { params: { amount, account: accountType, positions } })
  return data
}

export async function fetchSuggestions(query) {
  const { data } = await api.get('/suggest', { params: { q: query } })
  return data
}

export async function fetchBacktest(ticker, window = '3mo') {
  const { data } = await api.get(`/backtest/${ticker}`, { params: { window } })
  return data
}

export async function searchTicker(query) {
  const { data } = await api.get('/search', { params: { q: query } })
  return data
}

export async function fetchCryptoMarkets() {
  const { data } = await api.get('/crypto-markets')
  return data
}

export async function fetchCryptoSuggestions(query) {
  const { data } = await api.get('/crypto-suggest', { params: { q: query } })
  return data
}
