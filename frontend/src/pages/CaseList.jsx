import { useState } from 'react'
import { useCases } from '../hooks/useCases'
import CaseCard from '../components/CaseCard'
import { motion } from 'framer-motion'

const STATUS_FILTERS = [
  { value: '', label: 'All Cases' },
  { value: 'reported', label: 'Reported' },
  { value: 'fir_filed', label: 'FIR Filed' },
  { value: 'arrested', label: 'Arrested' },
  { value: 'trial', label: 'Trial' },
  { value: 'verdict', label: 'Verdict' },
  { value: 'appeal', label: 'Appeal' },
]

export default function CaseList() {
  const [status, setStatus] = useState('')
  const [search, setSearch] = useState('')
  const [province, setProvince] = useState('')

  const { data, isLoading } = useCases({ category: 'case', status: status || undefined, search: search || undefined, province: province || undefined, limit: 50 })

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}>
        <h1 className="text-3xl md:text-4xl font-display font-bold text-text-primary mb-2">
          All Cases
        </h1>
        <p className="text-text-secondary mb-8">
          Tracking {data?.total || 0} cases across Pakistan
        </p>
      </motion.div>

      <div className="flex flex-col md:flex-row gap-4 mb-8">
        <input
          type="text"
          placeholder="Search by title, victim, or accused name..."
          className="input-field flex-1"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
        <select
          className="input-field md:w-48"
          value={province}
          onChange={(e) => setProvince(e.target.value)}
        >
          <option value="">All Provinces</option>
          <option value="Punjab">Punjab</option>
          <option value="Sindh">Sindh</option>
          <option value="KPK">KPK</option>
          <option value="Balochistan">Balochistan</option>
        </select>
      </div>

      <div className="flex flex-wrap gap-2 mb-8">
        {STATUS_FILTERS.map((f) => (
          <button
            key={f.value}
            onClick={() => setStatus(f.value)}
            className={`px-4 py-1.5 rounded-full text-sm font-medium transition-colors ${
              status === f.value
                ? 'bg-primary text-white'
                : 'bg-surface text-text-secondary border border-border hover:border-primary hover:text-primary'
            }`}
          >
            {f.label}
          </button>
        ))}
      </div>

      {isLoading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {[...Array(6)].map((_, i) => (
            <div key={i} className="case-card p-5 animate-pulse">
              <div className="bg-border h-16 w-16 rounded-lg mb-4" />
              <div className="bg-border h-6 w-3/4 rounded mb-2" />
              <div className="bg-border h-4 w-1/2 rounded mb-3" />
              <div className="bg-border h-4 w-1/3 rounded" />
            </div>
          ))}
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {data?.cases?.map((caseItem, i) => (
            <CaseCard key={caseItem.id} case={caseItem} index={i} />
          ))}
        </div>
      )}

      {!isLoading && data?.cases?.length === 0 && (
        <div className="text-center py-16">
          <p className="text-text-secondary text-lg">No cases found matching your filters.</p>
        </div>
      )}
    </div>
  )
}
