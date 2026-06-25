import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'

export default function PoliticianCard({ politician, index = 0 }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, delay: index * 0.05 }}
    >
      <Link
        to={`/politicians/${politician.id}`}
        className="block case-card p-5 group"
      >
        <div className="flex items-center gap-4">
          <div className="w-14 h-14 rounded-full bg-surface border border-border overflow-hidden flex-shrink-0">
            {politician.photo_url ? (
              <img src={politician.photo_url} alt={politician.name} className="w-full h-full object-cover" />
            ) : (
              <div className="w-full h-full flex items-center justify-center text-text-secondary text-lg font-bold">
                {politician.name?.charAt(0)}
              </div>
            )}
          </div>
          <div className="flex-1 min-w-0">
            <h3 className="font-display text-lg font-bold text-text-primary group-hover:text-primary transition-colors truncate">
              {politician.name}
            </h3>
            <div className="flex items-center gap-2 mt-1">
              <span className="text-text-secondary text-sm">{politician.party}</span>
              {politician.assembly && (
                <>
                  <span className="text-text-secondary">•</span>
                  <span className="text-text-secondary text-sm capitalize">{politician.assembly}</span>
                </>
              )}
            </div>
            {politician.constituency && (
              <p className="text-text-secondary text-xs mt-1 truncate">
                {politician.constituency}
              </p>
            )}
          </div>
        </div>
      </Link>
    </motion.div>
  )
}
