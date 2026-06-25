import { useState } from 'react'
import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import StatusBadge from './StatusBadge'
import { formatIncidentTime } from '../utils/formatTime'

function SafeImage({ src, alt, className }) {
  const [failed, setFailed] = useState(false)
  if (failed || !src) {
    return (
      <div className={`${className} bg-surface border border-border flex items-center justify-center`}>
        <span className="text-text-secondary text-xs">No Image</span>
      </div>
    )
  }
  return (
    <img
      src={src}
      alt={alt}
      className={className}
      onError={() => setFailed(true)}
      referrerPolicy="no-referrer"
    />
  )
}

function SolvedOverlay() {
  return (
    <div style={{
      position: 'absolute',
      top: '10px', left: '10px', right: '10px', bottom: '10px',
      pointerEvents: 'none',
      zIndex: 10,
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      opacity: 0.82,
    }}>
      <svg viewBox="0 0 200 200" width="160" height="160" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <filter id="rough">
            <feTurbulence type="fractalNoise" baseFrequency="0.04" numOctaves="5" result="noise"/>
            <feDisplacementMap in="SourceGraphic" in2="noise" scale="6" xChannelSelector="R" yChannelSelector="G"/>
          </filter>
        </defs>
        <line x1="18" y1="18" x2="182" y2="182"
          stroke="#8B0000" strokeWidth="14" strokeLinecap="round"
          filter="url(#rough)" opacity="0.9"/>
        <line x1="182" y1="18" x2="18" y2="182"
          stroke="#8B0000" strokeWidth="14" strokeLinecap="round"
          filter="url(#rough)" opacity="0.9"/>
        <line x1="20" y1="16" x2="184" y2="180"
          stroke="#C0392B" strokeWidth="7" strokeLinecap="round"
          filter="url(#rough)" opacity="0.7"/>
        <line x1="184" y1="16" x2="20" y2="180"
          stroke="#C0392B" strokeWidth="7" strokeLinecap="round"
          filter="url(#rough)" opacity="0.7"/>
      </svg>
    </div>
  )
}

export default function CaseCard({ case: caseData, index = 0 }) {
  const isSolved = caseData.verdict === 'convicted' || caseData.current_status === 'convicted'
  const timeLabel = formatIncidentTime(caseData.incident_date)

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, delay: index * 0.05 }}
    >
      <Link to={`/cases/${caseData.id}`} className="block case-card group relative overflow-hidden">
        {isSolved && <SolvedOverlay />}
        <div className="p-5">
          <div className="flex gap-4 mb-4">
            <SafeImage
              src={caseData.victim_photo_url}
              alt={caseData.victim_name || 'Victim'}
              className="w-16 h-16 rounded-lg overflow-hidden object-cover flex-shrink-0"
            />
            <SafeImage
              src={caseData.accused_photo_url}
              alt={caseData.accused_name || 'Accused'}
              className="w-16 h-16 rounded-lg overflow-hidden object-cover flex-shrink-0"
            />
          </div>

          <h3 className="font-display text-lg font-bold text-text-primary mb-2 line-clamp-2 group-hover:text-primary transition-colors">
            {caseData.title}
          </h3>

          <div className="flex items-center gap-3 mb-3 flex-wrap">
            <StatusBadge status={caseData.current_status} />
            {isSolved && <StatusBadge status="case_closed" />}
            {caseData.rti_ignored && (
              <StatusBadge status="rti_ignored" />
            )}
            {caseData.location_province && (
              <span className="text-text-secondary text-xs font-medium">
                {caseData.location_district || caseData.location_city || ''}{caseData.location_district && caseData.location_city ? ', ' : ''}{caseData.location_city || ''} • {caseData.location_province}
              </span>
            )}
          </div>

          <div className="flex items-center justify-between">
            {timeLabel && <span className="text-text-secondary text-xs font-mono">{timeLabel}</span>}
            <span className="text-primary text-sm font-medium group-hover:underline ml-auto">
              View Case →
            </span>
          </div>
        </div>
      </Link>
    </motion.div>
  )
}
