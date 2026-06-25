import apiClient from './client'

export async function fetchCases(params = {}) {
  const { data } = await apiClient.get('/cases', { params })
  return data
}

export async function fetchCase(id) {
  const { data } = await apiClient.get(`/cases/${id}`)
  return data
}

export async function fetchCaseEvents(id) {
  const { data } = await apiClient.get(`/cases/${id}/events`)
  return data
}

export async function fetchCaseStats() {
  const { data } = await apiClient.get('/cases/stats/summary')
  return data
}
