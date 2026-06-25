import { useState } from 'react'
import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { usePoliticians } from '../hooks/usePoliticians'

const PARTIES = ['PTI', 'PML-N', 'PPP', 'MQM-P', 'JUI-F', 'QWP', 'AML', 'ANP', 'BAP', 'Others']
const ASSEMBLIES = ['national', 'punjab', 'sindh', 'kpk', 'balochistan']

function ScoreBadge({ score }) {
  if (score === null || score === undefined) return null
  let color = ''
  if (score >= 70) color = 'bg-verdict-green/20 text-verdict-green'
  else if (score >= 40) color = 'bg-warning-yellow/20 text-warning-yellow'
  else color = 'bg-danger-red/20 text-danger-red'
  return <span className={`px-2 py-0.5 rounded text-xs font-bold ${color}`}>{score}%</span>
}

export default function Politicians() {
  const [search, setSearch] = useState('')
  const [party, setParty] = useState('')
  const [assembly, setAssembly] = useState('')
  const [province, setProvince] = useState('')

  const { data: politicians, isLoading } = usePoliticians({
    search: search || undefined,
    party: party || undefined,
    assembly: assembly || undefined,
    province: province || undefined,
    limit: 100,
  })

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}>
        <h1 className="text-3xl md:text-4xl font-display font-bold text-text-primary mb-2">Politicians</h1>
        <p className="text-text-secondary mb-4">Voting records on women's protection, child safety, and criminal reform bills.</p>
        <div className="bg-surface border border-border rounded-lg p-4 mb-8">
          <p className="text-text-secondary text-xs">
            <strong>GBV Score</strong> = % of gender-based violence bills each politician voted YES on.
            <span className="text-verdict-green ml-2">● 70%+</span>
            <span className="text-warning-yellow ml-2">● 40–70%</span>
            <span className="text-danger-red ml-2">● Below 40%</span>
          </p>
        </div>
      </motion.div>

      <div className="flex flex-col md:flex-row gap-3 mb-8">
        <input type="text" className="input-field flex-1" placeholder="Search by name or party..."
          value={search} onChange={(e) => setSearch(e.target.value)} />
        <select className="input-field md:w-40" value={party} onChange={(e) => setParty(e.target.value)}>
          <option value="">All Parties</option>
          {PARTIES.map(p => <option key={p} value={p}>{p}</option>)}
        </select>
        <select className="input-field md:w-40" value={assembly} onChange={(e) => setAssembly(e.target.value)}>
          <option value="">All Assemblies</option>
          {ASSEMBLIES.map(a => <option key={a} value={a}>{a.charAt(0).toUpperCase() + a.slice(1)}</option>)}
        </select>
        <select className="input-field md:w-40" value={province} onChange={(e) => setProvince(e.target.value)}>
          <option value="">All Provinces</option>
          <option value="Punjab">Punjab</option>
          <option value="Sindh">Sindh</option>
          <option value="KPK">KPK</option>
          <option value="Balochistan">Balochistan</option>
          <option value="Islamabad">Islamabad</option>
        </select>
      </div>

      {isLoading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {[...Array(6)].map((_, i) => (
            <div key={i} className="case-card p-4 animate-pulse">
              <div className="flex items-center gap-4">
                <div className="w-14 h-14 rounded-full bg-border" />
                <div className="flex-1"><div className="bg-border h-5 w-3/4 rounded mb-2" /><div className="bg-border h-4 w-1/2 rounded" /></div>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {politicians?.map((pol, i) => (
            <motion.div key={pol.id} initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.03 }}>
              <Link to={`/politicians/${pol.id}`} className="block case-card p-4 group">
                <div className="flex items-center gap-4">
                  <div className="w-14 h-14 rounded-full bg-surface border border-border overflow-hidden flex-shrink-0">
                    {pol.photo_url ? (
                      <img src={pol.photo_url} alt={pol.name} className="w-full h-full object-cover"
                        onError={(e) => { e.target.style.display = 'none'; e.target.parentElement.innerHTML = `<span class='flex items-center justify-center w-full h-full text-text-secondary text-lg font-bold'>${pol.name?.charAt(0)}</span>` }} />
                    ) : (
                      <div className="w-full h-full flex items-center justify-center text-text-secondary text-lg font-bold">{pol.name?.charAt(0)}</div>
                    )}
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2">
                      <h3 className="font-display text-base font-bold text-text-primary group-hover:text-primary transition-colors truncate">{pol.name}</h3>
                      <ScoreBadge score={pol.gbv_score} />
                    </div>
                    <div className="flex items-center gap-2 mt-0.5">
                      <span className="text-xs px-2 py-0.5 rounded bg-primary/20 text-primary font-medium">{pol.party}</span>
                      <span className="text-text-secondary text-xs capitalize">{pol.assembly}</span>
                    </div>
                    {pol.constituency && <p className="text-text-secondary text-xs mt-0.5 truncate">{pol.constituency}</p>}
                  </div>
                </div>
              </Link>
            </motion.div>
          ))}
        </div>
      )}
      {!isLoading && politicians?.length === 0 && (
        <div className="text-center py-16"><p className="text-text-secondary text-lg">No politicians found.</p></div>
      )}
    </div>
  )
}
