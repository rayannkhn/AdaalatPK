import { useState } from 'react'
import { motion } from 'framer-motion'
import { useMutation } from '@tanstack/react-query'
import apiClient from '../api/client'

export default function SubscriptionForm({ caseId, caseTitle }) {
  const [show, setShow] = useState(false)
  const [email, setEmail] = useState('')

  const mutation = useMutation({
    mutationFn: () => apiClient.post('/subscriptions', {
      case_id: caseId,
      email: email,
    }),
  })

  const handleSubmit = (e) => {
    e.preventDefault()
    mutation.mutate()
  }

  return (
    <div className="bg-surface border border-border rounded-lg p-6">
      <h3 className="font-display text-xl font-bold text-text-primary mb-2">
        Follow This Case
      </h3>
      <p className="text-text-secondary text-sm mb-4">
        Get notified when this case status changes.
      </p>

      {!show ? (
        <button onClick={() => setShow(true)} className="btn-primary w-full">
          Follow this case
        </button>
      ) : (
        <motion.form
          initial={{ opacity: 0, height: 0 }}
          animate={{ opacity: 1, height: 'auto' }}
          onSubmit={handleSubmit}
          className="space-y-3"
        >
          <input
            type="email"
            required
            className="input-field"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="Enter your email"
          />
          <div className="flex gap-2">
            <button
              type="submit"
              disabled={mutation.isPending}
              className="btn-primary flex-1 disabled:opacity-50"
            >
              {mutation.isPending ? 'Subscribing...' : 'Subscribe'}
            </button>
            <button type="button" onClick={() => setShow(false)} className="btn-outline">
              Cancel
            </button>
          </div>
          {mutation.isSuccess && (
            <div>
              <p className="text-verdict-green text-sm">✓ Subscribed! Your email is saved.</p>
              <p className="text-warning-yellow text-xs mt-1">
                Email notifications require a SendGrid API key to be configured on the server.
              </p>
            </div>
          )}
          {mutation.isError && (
            <p className="text-danger-red text-sm">Failed to subscribe. Please try again.</p>
          )}
        </motion.form>
      )}
    </div>
  )
}
