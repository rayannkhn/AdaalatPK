import { useQuery } from '@tanstack/react-query'
import { fetchCases, fetchCase, fetchCaseEvents, fetchCaseStats } from '../api/cases'

export function useCases(params) {
  return useQuery({
    queryKey: ['cases', params],
    queryFn: () => fetchCases(params),
  })
}

export function useCase(id) {
  return useQuery({
    queryKey: ['case', id],
    queryFn: () => fetchCase(id),
    enabled: !!id,
  })
}

export function useCaseEvents(id) {
  return useQuery({
    queryKey: ['case-events', id],
    queryFn: () => fetchCaseEvents(id),
    enabled: !!id,
  })
}

export function useCaseStats() {
  return useQuery({
    queryKey: ['case-stats'],
    queryFn: fetchCaseStats,
  })
}
