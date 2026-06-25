import { useState, useEffect } from 'react'
import { useParams, Link, useNavigate } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { useMutation, useQuery } from '@tanstack/react-query'
import apiClient from '../api/client'
import { useCase } from '../hooks/useCases'

const CNIC_REGEX = /^\d{5}-\d{7}-\d$/

export default function RTIPage() {
  const { caseId } = useParams()
  const navigate = useNavigate()
  const { data: caseData } = useCase(caseId)
  const [step, setStep] = useState(1)
  const [searchQuery, setSearchQuery] = useState('')
  const [selectedCase, setSelectedCase] = useState(null)
  const [form, setForm] = useState({
    requesterName: '',
    requesterCNIC: '',
    requesterEmail: '',
    province: '',
    authorityType: 'police',
  })
  const [result, setResult] = useState(null)

  const searchQuery_ = useQuery({
    queryKey: ['cases-search', searchQuery],
    queryFn: () => apiClient.get('/cases', { params: { search: searchQuery, limit: 10 } }).then(r => r.data),
    enabled: searchQuery.length >= 3,
  })

  useEffect(() => {
    if (caseData) {
      setSelectedCase(caseData)
      setForm(f => ({ ...f, province: caseData.location_province || 'Punjab' }))
    }
  }, [caseData])

  const generateMutation = useMutation({
    mutationFn: (data) => apiClient.post('/rti/generate', data),
  })

  const sendMutation = useMutation({
    mutationFn: (data) => apiClient.post('/rti/send', data),
    onSuccess: (r) => setResult(r.data),
  })

  const activeCase = selectedCase || caseData

  const handleGenerate = () => {
    if (!activeCase) return
    generateMutation.mutate({
      case_id: activeCase.id,
      requester_name: form.requesterName,
      requester_cnic: form.requesterCNIC,
      requester_email: form.requesterEmail,
      authority_type: form.authorityType,
    })
  }

  const handleSend = () => {
    if (!activeCase) return
    sendMutation.mutate({
      case_id: activeCase.id,
      requester_name: form.requesterName,
      requester_cnic: form.requesterCNIC,
      requester_email: form.requesterEmail,
      authority_type: form.authorityType,
    })
  }

  const canProceed = form.requesterName && form.requesterEmail && CNIC_REGEX.test(form.requesterCNIC)

  return (
    <div className="max-w-2xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <Link to={activeCase ? `/cases/${activeCase.id}` : '/cases'} className="text-text-secondary hover:text-primary text-sm mb-6 inline-block">
        ← Back
      </Link>

      <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}>
        <h1 className="text-3xl font-display font-bold text-text-primary mb-2">Right to Information</h1>
        <p className="text-text-secondary mb-8">File an RTI request to track a case's legal progress.</p>
      </motion.div>

      {/* Step indicator */}
      <div className="flex items-center gap-2 mb-8">
        {[1, 2, 3].map((s) => (
          <div key={s} className="flex items-center gap-2">
            <div className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold ${
              step >= s ? 'bg-primary text-white' : 'bg-surface text-text-secondary border border-border'
            }`}>{s}</div>
            <span className={`text-xs ${step >= s ? 'text-text-primary' : 'text-text-secondary'}`}>
              {s === 1 ? 'Find Case' : s === 2 ? 'Your Details' : 'Review & Send'}
            </span>
            {s < 3 && <div className="w-8 h-px bg-border" />}
          </div>
        ))}
      </div>

      <div className="bg-surface border border-border rounded-lg p-6">
        {/* Step 1: Find Case */}
        {step === 1 && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
            <h2 className="font-display text-xl font-bold text-text-primary mb-4">Find the Case</h2>
            <input
              type="text"
              className="input-field mb-4"
              placeholder="Search by case name, victim, or FIR number..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
            {searchQuery_.data?.cases?.length > 0 && (
              <div className="space-y-2 max-h-60 overflow-y-auto">
                {searchQuery_.data.cases.map((c) => (
                  <button
                    key={c.id}
                    onClick={() => { setSelectedCase(c); setForm(f => ({ ...f, province: c.location_province || 'Punjab' })) }}
                    className={`w-full text-left p-3 rounded-lg border transition-colors ${
                      selectedCase?.id === c.id ? 'border-primary bg-primary/10' : 'border-border hover:border-primary/50'
                    }`}
                  >
                    <p className="text-text-primary text-sm font-medium">{c.title}</p>
                    <p className="text-text-secondary text-xs">{c.location_province} • {c.current_status}</p>
                  </button>
                ))}
              </div>
            )}
            {searchQuery.length >= 3 && searchQuery_.data?.cases?.length === 0 && (
              <p className="text-text-secondary text-sm">No cases found. Try a different search.</p>
            )}
            {activeCase && (
              <div className="mt-4 p-3 bg-primary/10 border border-primary/30 rounded-lg">
                <p className="text-text-primary text-sm font-medium">Selected: {activeCase.title}</p>
              </div>
            )}
            <button
              onClick={() => setStep(2)}
              disabled={!activeCase}
              className="btn-primary mt-4 disabled:opacity-50"
            >
              Next →
            </button>
          </motion.div>
        )}

        {/* Step 2: Your Details */}
        {step === 2 && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
            <h2 className="font-display text-xl font-bold text-text-primary mb-4">Your Details</h2>
            <div className="space-y-3">
              <div>
                <label className="block text-text-secondary text-sm mb-1">Full Name *</label>
                <input type="text" required className="input-field" value={form.requesterName}
                  onChange={(e) => setForm({ ...form, requesterName: e.target.value })}
                  placeholder="As per CNIC" />
              </div>
              <div>
                <label className="block text-text-secondary text-sm mb-1">CNIC * (XXXXX-XXXXXXX-X)</label>
                <input type="text" required className="input-field" value={form.requesterCNIC}
                  onChange={(e) => setForm({ ...form, requesterCNIC: e.target.value })}
                  placeholder="XXXXX-XXXXXXX-X" maxLength={15}
                  style={form.requesterCNIC && !CNIC_REGEX.test(form.requesterCNIC) ? { borderColor: '#C0392B' } : {}} />
                {form.requesterCNIC && !CNIC_REGEX.test(form.requesterCNIC) && (
                  <p className="text-danger-red text-xs mt-1">Format: XXXXX-XXXXXXX-X</p>
                )}
              </div>
              <div>
                <label className="block text-text-secondary text-sm mb-1">Email *</label>
                <input type="email" required className="input-field" value={form.requesterEmail}
                  onChange={(e) => setForm({ ...form, requesterEmail: e.target.value })}
                  placeholder="For RTI confirmation & updates" />
              </div>
              <div>
                <label className="block text-text-secondary text-sm mb-1">Province</label>
                <select className="input-field" value={form.province}
                  onChange={(e) => setForm({ ...form, province: e.target.value })}>
                  <option value="Punjab">Punjab</option>
                  <option value="Sindh">Sindh</option>
                  <option value="KPK">KPK</option>
                  <option value="Balochistan">Balochistan</option>
                </select>
              </div>
              <div>
                <label className="block text-text-secondary text-sm mb-1">Authority</label>
                <select className="input-field" value={form.authorityType}
                  onChange={(e) => setForm({ ...form, authorityType: e.target.value })}>
                  <option value="police">Police (IGP Office)</option>
                  <option value="court">High Court Registrar</option>
                </select>
              </div>
            </div>
            <div className="flex gap-3 mt-6">
              <button onClick={() => setStep(1)} className="btn-outline">← Back</button>
              <button onClick={() => setStep(3)} disabled={!canProceed}
                className="btn-primary flex-1 disabled:opacity-50">
                Next →
              </button>
            </div>
          </motion.div>
        )}

        {/* Step 3: Review & Send */}
        {step === 3 && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
            <h2 className="font-display text-xl font-bold text-text-primary mb-4">Review & Send</h2>

            <div className="bg-background border border-border rounded-lg p-4 mb-4 text-sm space-y-1">
              <p><span className="text-text-secondary">Case:</span> <span className="text-text-primary">{activeCase?.title}</span></p>
              <p><span className="text-text-secondary">Requester:</span> <span className="text-text-primary">{form.requesterName}</span></p>
              <p><span className="text-text-secondary">CNIC:</span> <span className="text-text-primary">{form.requesterCNIC}</span></p>
              <p><span className="text-text-secondary">Email:</span> <span className="text-text-primary">{form.requesterEmail}</span></p>
              <p><span className="text-text-secondary">Authority:</span> <span className="text-text-primary">{form.authorityType === 'police' ? 'Police (IGP Office)' : 'High Court Registrar'} — {form.province}</span></p>
            </div>

            {result && (
              <motion.div initial={{ opacity: 0, height: 0 }} animate={{ opacity: 1, height: 'auto' }}
                className="p-4 bg-verdict-green/10 border border-verdict-green/30 rounded-lg mb-4">
                <p className="text-verdict-green font-medium mb-1">✓ RTI Sent Successfully</p>
                <p className="text-text-secondary text-xs">To: {result.authority_name} ({result.authority_email})</p>
                <p className="text-text-secondary text-xs">You were BCC'd for your records.</p>
                <p className="text-text-secondary text-xs">Expected response by: {result.due_date ? new Date(result.due_date).toLocaleDateString() : '30 days'}</p>
                <p className="text-text-secondary text-xs font-mono mt-1">Tracking ID: {result.id}</p>
              </motion.div>
            )}

            {generateMutation.data && !result && (
              <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}
                className="p-4 bg-verdict-green/10 border border-verdict-green/30 rounded-lg mb-4">
                <p className="text-verdict-green font-medium mb-1">✓ PDF Generated</p>
                <p className="text-text-secondary text-xs">RTI ID: {generateMutation.data.id}</p>
              </motion.div>
            )}

            <div className="flex gap-3 mt-4">
              <button onClick={() => setStep(2)} className="btn-outline">← Back</button>
              <button onClick={handleGenerate} disabled={generateMutation.isPending}
                className="btn-outline flex-1 disabled:opacity-50">
                {generateMutation.isPending ? 'Generating...' : 'Download PDF'}
              </button>
              <button onClick={handleSend} disabled={sendMutation.isPending || !canProceed}
                className="btn-primary flex-1 disabled:opacity-50">
                {sendMutation.isPending ? 'Sending...' : 'Send via Email'}
              </button>
            </div>

            {(generateMutation.isError || sendMutation.isError) && (
              <p className="text-danger-red text-sm mt-2">
                {generateMutation.error?.message || sendMutation.error?.message || 'An error occurred'}
              </p>
            )}
          </motion.div>
        )}
      </div>
    </div>
  )
}
