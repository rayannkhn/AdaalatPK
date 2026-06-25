import { useState } from 'react'
import { motion } from 'framer-motion'
import { useMutation } from '@tanstack/react-query'
import { createRTI } from '../api/rti'

export default function RTIGenerator({ caseId, caseTitle, onSuccess }) {
  const [showForm, setShowForm] = useState(false)
  const [formData, setFormData] = useState({
    requesterName: '',
    requesterEmail: '',
    authorityType: 'police',
  })

  const mutation = useMutation({
    mutationFn: (data) => createRTI({ caseId, ...data }),
    onSuccess: (result) => {
      setFormData({ requesterName: '', requesterEmail: '', authorityType: 'police' })
      setShowForm(false)
      if (onSuccess) onSuccess(result)
    },
  })

  const handleSubmit = (e) => {
    e.preventDefault()
    mutation.mutate(formData)
  }

  return (
    <div className="bg-surface border border-border rounded-lg p-6">
      <h3 className="font-display text-xl font-bold text-text-primary mb-2">
        File an RTI for This Case
      </h3>
      <p className="text-text-secondary text-sm mb-4">
        Generate a legally formatted Right to Information request addressed to the relevant police or court authority.
      </p>

      {!showForm ? (
        <button
          onClick={() => setShowForm(true)}
          className="btn-primary"
        >
          Generate RTI Request
        </button>
      ) : (
        <motion.form
          initial={{ opacity: 0, height: 0 }}
          animate={{ opacity: 1, height: 'auto' }}
          onSubmit={handleSubmit}
          className="space-y-4"
        >
          <div>
            <label className="block text-text-secondary text-sm mb-1">Your Name</label>
            <input
              type="text"
              required
              className="input-field"
              value={formData.requesterName}
              onChange={(e) => setFormData({ ...formData, requesterName: e.target.value })}
              placeholder="Enter your full name"
            />
          </div>
          <div>
            <label className="block text-text-secondary text-sm mb-1">Your Email</label>
            <input
              type="email"
              required
              className="input-field"
              value={formData.requesterEmail}
              onChange={(e) => setFormData({ ...formData, requesterEmail: e.target.value })}
              placeholder="Enter your email address"
            />
          </div>
          <div>
            <label className="block text-text-secondary text-sm mb-1">Authority Type</label>
            <select
              className="input-field"
              value={formData.authorityType}
              onChange={(e) => setFormData({ ...formData, authorityType: e.target.value })}
            >
              <option value="police">Police Department</option>
              <option value="court">High Court Registrar</option>
            </select>
          </div>
          <div className="flex gap-3">
            <button
              type="submit"
              disabled={mutation.isPending}
              className="btn-primary disabled:opacity-50"
            >
              {mutation.isPending ? 'Generating...' : 'Generate & Send'}
            </button>
            <button
              type="button"
              onClick={() => setShowForm(false)}
              className="btn-outline"
            >
              Cancel
            </button>
          </div>
          {mutation.isSuccess && (
            <p className="text-verdict-green text-sm">
              RTI request generated successfully! You can download it from the RTI page.
            </p>
          )}
          {mutation.isError && (
            <p className="text-danger-red text-sm">
              {mutation.error?.message || 'Failed to generate RTI. Please try again.'}
            </p>
          )}
        </motion.form>
      )}
    </div>
  )
}
