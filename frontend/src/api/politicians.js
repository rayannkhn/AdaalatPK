import apiClient from './client'

export async function fetchPoliticians(params = {}) {
  const { data } = await apiClient.get('/politicians', { params })
  return data
}

export async function fetchPolitician(id) {
  const { data } = await apiClient.get(`/politicians/${id}`)
  return data
}

export async function fetchBills(params = {}) {
  const { data } = await apiClient.get('/politicians/bills/list', { params })
  return data
}

export async function createSubscription({ caseId, email, whatsapp }) {
  const { data } = await apiClient.post('/subscriptions', {
    case_id: caseId,
    email,
    whatsapp,
  })
  return data
}
