import apiClient from './client'

export async function createRTI({ caseId, requesterName, requesterEmail, authorityType = 'police' }) {
  const { data } = await apiClient.post('/rti', {
    case_id: caseId,
    requester_name: requesterName,
    requester_email: requesterEmail,
    authority_type: authorityType,
  })
  return data
}

export async function downloadRTI(rtiId) {
  const { data } = await apiClient.get(`/rti/${rtiId}/download`, {
    responseType: 'blob',
  })
  const url = window.URL.createObjectURL(new Blob([data]))
  const link = document.createElement('a')
  link.href = url
  link.setAttribute('download', `rti_${rtiId}.pdf`)
  document.body.appendChild(link)
  link.click()
  link.remove()
  window.URL.revokeObjectURL(url)
}
