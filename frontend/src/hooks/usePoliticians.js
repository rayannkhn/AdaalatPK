import { useQuery } from '@tanstack/react-query'
import { fetchPoliticians, fetchPolitician, fetchBills } from '../api/politicians'

export function usePoliticians(params) {
  return useQuery({
    queryKey: ['politicians', params],
    queryFn: () => fetchPoliticians(params),
  })
}

export function usePolitician(id) {
  return useQuery({
    queryKey: ['politician', id],
    queryFn: () => fetchPolitician(id),
    enabled: !!id,
  })
}

export function useBills(params) {
  return useQuery({
    queryKey: ['bills', params],
    queryFn: () => fetchBills(params),
  })
}
