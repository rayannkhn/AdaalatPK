import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { useMutation } from '@tanstack/react-query'
import apiClient from '../api/client'

export default function ReportIssueModal({ caseId, isOpen, onClose }) {
  const [form, setForm] = useState({
    reporter_name: '',
    reporter_email: '',
    issue_type: 'incorrect_info',
    description: '',
  })

  const mutation = useMutation({
    mutationFn: (data) => apiClient.post('/feedback/report-issue', data),
    onSuccess: () => {
      setForm({ reporter_name: '', reporter_email: '', issue_type: 'incorrect_info', description: '' })
    },
  })

  const handleSubmit = (e) => {
    e.preventDefault()
    mutation.mutate({ ...form, case_id: caseId })
  }

  return (
    <AnimatePresence>
      {isOpen && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          className="fixed inset-0 bg-black/70 z-50 flex items-center justify-center p-4"
          onClick={onClose}
        >
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.95 }}
            className="bg-surface border border-border rounded-xl p-6 w-full max-w-md"
            onClick={(e) => e.stopPropagation()}
          >
            <h2 className="font-display text-xl font-bold text-text-primary mb-4">Report an Issue</h2>

            {mutation.isSuccess ? (
              <div className="text-center py-6">
                <p className="text-verdict-green font-medium mb-2">✓ Report Submitted</p>
                <p className="text-text-secondary text-sm">We'll review it within 48 hours.</p>
                <button onClick={onClose} className="btn-primary mt-4">Close</button>
              </div>
            ) : (
              <form onSubmit={handleSubmit} className="space-y-3">
                <div>
                  <label className="block text-text-secondary text-sm mb-1">Issue Type</label>
                  <select
                    className="input-field"
                    value={form.issue_type}
                    onChange={(e) => setForm({ ...form, issue_type: e.target.value })}
                  >
                    <option value="incorrect_info">Incorrect Information</option>
                    <option value="missing_info">Missing Information</option>
                    <option value="wrong_status">Wrong Case Status</option>
                    <option value="privacy_concern">Privacy Concern</option>
                    <option value="other">Other</option>
                  </select>
                </div>
                <div>
                  <label className="block text-text-secondary text-sm mb-1">Your Name (optional)</label>
                  <input
                    type="text"
                    className="input-field"
                    value={form.reporter_name}
                    onChange={(e) => setForm({ ...form, reporter_name: e.target.value })}
                    placeholder="Enter your name"
                  />
                </div>
                <div>
                  <label className="block text-text-secondary text-sm mb-1">Your Email (optional)</label>
                  <input
                    type="email"
                    className="input-field"
                    value={form.reporter_email}
                    onChange={(e) => setForm({ ...form, reporter_email: e.target.value })}
                    placeholder="So we can follow up"
                  />
                </div>
                <div>
                  <label className="block text-text-secondary text-sm mb-1">Description *</label>
                  <textarea
                    required
                    className="input-field min-h-[100px] resize-y"
                    value={form.description}
                    onChange={(e) => setForm({ ...form, description: e.target.value })}
                    placeholder="Describe the issue..."
                  />
                </div>
                <div className="flex gap-2">
                  <button type="submit" disabled={mutation.isPending} className="btn-primary flex-1 disabled:opacity-50">
                    {mutation.isPending ? 'Submitting...' : 'Submit Report'}
                  </button>
                  <button type="button" onClick={onClose} className="btn-outline">Cancel</button>
                </div>
                {mutation.isError && (
                  <p className="text-danger-red text-sm">Failed to submit. Try again.</p>
                )}
              </form>
            )}
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  )
}
