import { motion } from 'framer-motion'
import dayjs from 'dayjs'

const STATUS_ICONS = {
  reported: '🔍',
  fir_filed: '📋',
  arrested: '🔗',
  trial: '⚖️',
  verdict: '📜',
  convicted: '⛓️',
  acquitted: '🔓',
  appeal: '📤',
}

export default function CaseTimeline({ events = [] }) {
  if (!events.length) {
    return (
      <div className="text-text-secondary text-sm py-8 text-center">
        No timeline events recorded yet.
      </div>
    )
  }

  return (
    <div className="relative">
      <div className="absolute left-4 top-0 bottom-0 w-px bg-border" />
      <div className="space-y-6">
        {events.map((event, i) => (
          <motion.div
            key={event.id || i}
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: i * 0.1 }}
            className="relative pl-10"
          >
            <div className="absolute left-2.5 top-1 w-3 h-3 rounded-full bg-primary border-2 border-background" />
            <div className="bg-surface border border-border rounded-lg p-4">
              <div className="flex items-center gap-2 mb-1">
                <span className="text-sm">{STATUS_ICONS[event.status] || '📌'}</span>
                <span className="text-xs font-mono text-text-secondary">
                  {event.event_date ? dayjs(event.event_date).format('MMM D, YYYY') : ''}
                </span>
              </div>
              <p className="text-text-primary text-sm">
                {event.description || event.status}
              </p>
              {event.source_url && (
                <a
                  href={event.source_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-primary text-xs hover:underline mt-1 inline-block"
                >
                  Source →
                </a>
              )}
            </div>
          </motion.div>
        ))}
      </div>
    </div>
  )
}
