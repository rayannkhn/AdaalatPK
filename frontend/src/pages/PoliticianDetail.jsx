import { useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { usePolitician } from '../hooks/usePoliticians'

function VoteBadge({ vote }) {
  const colors = { yes: 'bg-verdict-green/20 text-verdict-green', no: 'bg-danger-red/20 text-danger-red', abstain: 'bg-warning-yellow/20 text-warning-yellow', absent: 'bg-text-secondary/20 text-text-secondary' }
  return <span className={`px-3 py-1 rounded-full text-xs font-semibold uppercase ${colors[vote] || colors.absent}`}>{vote}</span>
}

function ScoreBadge({ score }) {
  if (score === null || score === undefined) return null
  let color = ''
  if (score >= 70) color = 'bg-verdict-green/20 text-verdict-green'
  else if (score >= 40) color = 'bg-warning-yellow/20 text-warning-yellow'
  else color = 'bg-danger-red/20 text-danger-red'
  return <span className={`px-3 py-1 rounded-full text-sm font-bold ${color}`}>{score}% GBV Score</span>
}

export default function PoliticianDetail() {
  const { id } = useParams()
  const { data: politician, isLoading, error } = usePolitician(id)
  const [quoteText, setQuoteText] = useState('')
  const [quotes, setQuotes] = useState([])

  if (isLoading) {
    return (
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="animate-pulse space-y-4">
          <div className="bg-border h-8 w-3/4 rounded" />
          <div className="bg-border h-4 w-1/2 rounded" />
          <div className="bg-border h-64 rounded-lg" />
        </div>
      </div>
    )
  }

  if (error || !politician) {
    return (
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12 text-center">
        <h2 className="text-2xl font-display font-bold text-text-primary mb-2">Politician Not Found</h2>
        <Link to="/politicians" className="btn-primary">Browse Politicians</Link>
      </div>
    )
  }

  const yesVotes = politician.votes?.filter(v => v.vote === 'yes').length || 0
  const noVotes = politician.votes?.filter(v => v.vote === 'no').length || 0
  const totalVotes = politician.votes?.length || 0

  const addQuote = () => {
    if (!quoteText.trim()) return
    setQuotes([...quotes, { text: quoteText, date: new Date().toISOString().split('T')[0] }])
    setQuoteText('')
  }

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <Link to="/politicians" className="text-text-secondary hover:text-primary text-sm mb-6 inline-block">← Back to Politicians</Link>

      <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}>
        <div className="bg-surface border border-border rounded-lg p-8 mb-8">
          <div className="flex flex-col md:flex-row items-start gap-6">
            <div className="w-24 h-24 rounded-full bg-background border border-border overflow-hidden flex-shrink-0">
              {politician.photo_url ? (
                <img src={politician.photo_url} alt={politician.name} className="w-full h-full object-cover"
                  onError={(e) => { e.target.style.display = 'none'; e.target.parentElement.innerHTML = `<div class='w-full h-full flex items-center justify-center text-text-secondary text-3xl font-bold'>${politician.name?.charAt(0)}</div>` }} />
              ) : (
                <div className="w-full h-full flex items-center justify-center text-text-secondary text-3xl font-bold">{politician.name?.charAt(0)}</div>
              )}
            </div>
            <div className="flex-1">
              <div className="flex items-center gap-3 flex-wrap">
                <h1 className="text-3xl font-display font-bold text-text-primary">{politician.name}</h1>
                <ScoreBadge score={politician.gbv_score} />
              </div>
              <div className="flex flex-wrap items-center gap-3 mt-2 mb-4">
                <span className="px-3 py-1 bg-primary/20 text-primary text-sm font-medium rounded-full">{politician.party}</span>
                <span className="text-text-secondary text-sm capitalize">{politician.assembly} Assembly</span>
                {politician.constituency && <span className="text-text-secondary text-sm">{politician.constituency}</span>}
              </div>
              <div className="flex items-center gap-6">
                <div className="text-center"><p className="text-2xl font-display font-bold text-text-primary">{politician.attendance_rate ?? '—'}%</p><p className="text-text-secondary text-xs">Attendance</p></div>
                <div className="text-center"><p className="text-2xl font-display font-bold text-verdict-green">{yesVotes}</p><p className="text-text-secondary text-xs">Yes Votes</p></div>
                <div className="text-center"><p className="text-2xl font-display font-bold text-danger-red">{noVotes}</p><p className="text-text-secondary text-xs">No Votes</p></div>
              </div>
            </div>
          </div>
        </div>
      </motion.div>

      <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }}>
        <h2 className="font-display text-2xl font-bold text-text-primary mb-4">Voting Record</h2>
        {politician.votes?.length > 0 ? (
          <div className="bg-surface border border-border rounded-lg overflow-hidden mb-8">
            <table className="w-full">
              <thead><tr className="border-b border-border">
                <th className="text-left p-4 text-text-secondary text-xs font-medium uppercase tracking-wider">Bill</th>
                <th className="text-left p-4 text-text-secondary text-xs font-medium uppercase tracking-wider">Category</th>
                <th className="text-left p-4 text-text-secondary text-xs font-medium uppercase tracking-wider">Date</th>
                <th className="text-left p-4 text-text-secondary text-xs font-medium uppercase tracking-wider">Vote</th>
              </tr></thead>
              <tbody>
                {politician.votes.map((v, i) => (
                  <tr key={i} className="border-b border-border last:border-0 hover:bg-background/50 transition-colors">
                    <td className="p-4 text-text-primary text-sm">{v.bill_title}</td>
                    <td className="p-4"><span className="text-text-secondary text-sm capitalize">{v.bill_category?.replace(/_/g, ' ') || '—'}</span></td>
                    <td className="p-4 text-text-secondary text-sm font-mono">{v.vote_date || '—'}</td>
                    <td className="p-4"><VoteBadge vote={v.vote} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="bg-surface border border-border rounded-lg p-8 text-center mb-8">
            <p className="text-text-secondary">No voting records available yet.</p>
          </div>
        )}
      </motion.div>

      <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }}>
        <h2 className="font-display text-2xl font-bold text-text-primary mb-4">Their Words vs Their Record</h2>
        <div className="bg-surface border border-border rounded-lg p-6">
          <p className="text-text-secondary text-sm mb-4">
            Add public statements made by this politician about gender-based violence, women's rights, or child safety.
            These will appear alongside their actual voting record.
          </p>
          <div className="flex gap-2 mb-4">
            <input type="text" className="input-field flex-1" placeholder="Paste a public quote with source..."
              value={quoteText} onChange={(e) => setQuoteText(e.target.value)} />
            <button onClick={addQuote} disabled={!quoteText.trim()} className="btn-primary disabled:opacity-50">Add</button>
          </div>
          {quotes.length > 0 ? (
            <div className="space-y-3">
              {quotes.map((q, i) => (
                <div key={i} className="p-3 bg-background border border-border rounded-lg">
                  <p className="text-text-primary text-sm italic">"{q.text}"</p>
                  <p className="text-text-secondary text-xs mt-1">Added {q.date}</p>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-text-secondary text-xs">No quotes added yet. This section is for collecting public statements to compare against voting records.</p>
          )}
          {politician.votes?.length > 0 && (
            <div className="mt-4 p-4 bg-background border border-border rounded-lg">
              <p className="text-text-secondary text-xs">
                <strong>Record summary:</strong> Voted YES on {yesVotes}/{totalVotes} GBV-related bills ({politician.gbv_score ?? 0}%).
                {politician.gbv_score >= 70 ? ' Consistent supporter of women protection legislation.' :
                 politician.gbv_score >= 40 ? ' Mixed record on women protection bills.' :
                 ' Poor record on women protection legislation.'}
              </p>
            </div>
          )}
        </div>
      </motion.div>
    </div>
  )
}
