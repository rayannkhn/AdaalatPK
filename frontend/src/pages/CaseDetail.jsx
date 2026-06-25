import { useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { useCase, useCaseEvents } from '../hooks/useCases'
import CaseTimeline from '../components/CaseTimeline'
import StatusBadge from '../components/StatusBadge'
import RTIGenerator from '../components/RTIGenerator'
import SubscriptionForm from '../components/SubscriptionForm'
import ReportIssueModal from '../components/ReportIssueModal'
import dayjs from 'dayjs'
import { formatIncidentTime } from '../utils/formatTime'

function SafeImage({ src, alt, className }) {
  const [failed, setFailed] = useState(false)
  if (failed || !src) {
    return (
      <div className={`${className} bg-background border border-border flex items-center justify-center`}>
        <span className="text-text-secondary text-xs">No Image</span>
      </div>
    )
  }
  return <img src={src} alt={alt} className={className} onError={() => setFailed(true)} referrerPolicy="no-referrer" />
}

export default function CaseDetail() {
  const { id } = useParams()
  const { data: caseData, isLoading, error } = useCase(id)
  const { data: events } = useCaseEvents(id)
  const [showReportModal, setShowReportModal] = useState(false)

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

  if (error || !caseData) {
    return (
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12 text-center">
        <h2 className="text-2xl font-display font-bold text-text-primary mb-2">Case Not Found</h2>
        <p className="text-text-secondary mb-4">This case does not exist or has been removed.</p>
        <Link to="/cases" className="btn-primary">Browse All Cases</Link>
      </div>
    )
  }

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <Link to="/cases" className="text-text-secondary hover:text-primary text-sm mb-6 inline-block">
        ← Back to Cases
      </Link>

      <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}>
        <div className="flex flex-wrap items-center gap-3 mb-4">
          <StatusBadge status={caseData.current_status} className="text-sm" />
          {caseData.location_province && (
            <span className="text-text-secondary text-sm font-mono">
              {[caseData.location_district, caseData.location_city, caseData.location_province].filter(Boolean).join(', ')}
            </span>
          )}
          {caseData.case_number && (
            <span className="text-text-secondary text-sm font-mono">
              {caseData.case_number}
            </span>
          )}
        </div>

        <h1 className="text-3xl md:text-4xl font-display font-bold text-text-primary mb-6">
          {caseData.title}
        </h1>
      </motion.div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 mb-12">
        <div className="lg:col-span-2 space-y-6">
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="bg-surface border border-border rounded-lg p-6"
          >
            <div className="flex gap-6 mb-6">
              <div className="text-center">
                <SafeImage
                  src={caseData.victim_photo_url}
                  alt={caseData.victim_name || 'Victim'}
                  className="w-28 h-28 rounded-lg overflow-hidden object-cover border border-border mb-2"
                />
                <p className="text-text-secondary text-xs font-medium">Victim</p>
                {caseData.victim_name && (
                  <p className="text-text-primary text-sm font-medium">{caseData.victim_name}</p>
                )}
                {caseData.victim_age && (
                  <p className="text-text-secondary text-xs">{caseData.victim_age} years</p>
                )}
              </div>

              <div className="text-center">
                <SafeImage
                  src={caseData.accused_photo_url}
                  alt={caseData.accused_name || 'Accused'}
                  className="w-28 h-28 rounded-lg overflow-hidden object-cover border border-border mb-2"
                />
                <p className="text-text-secondary text-xs font-medium">Accused</p>
                {caseData.accused_name && (
                  <p className="text-text-primary text-sm font-medium">{caseData.accused_name}</p>
                )}
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4 text-sm">
              <div>
                <p className="text-text-secondary">Incident Date</p>
                <p className="text-text-primary">
                  {caseData.incident_date ? dayjs(caseData.incident_date).format('MMMM D, YYYY') : 'Unknown'}
                </p>
                {formatIncidentTime(caseData.incident_date) && (
                  <p className="text-text-secondary text-xs mt-0.5">{formatIncidentTime(caseData.incident_date)}</p>
                )}
              </div>
              {caseData.victim_gender && (
                <div>
                  <p className="text-text-secondary">Gender</p>
                  <p className="text-text-primary capitalize">{caseData.victim_gender}</p>
                </div>
              )}
              {caseData.verdict && (
                <div>
                  <p className="text-text-secondary">Verdict</p>
                  <p className={`capitalize ${caseData.verdict === 'convicted' ? 'text-verdict-green' : 'text-danger-red'}`}>
                    {caseData.verdict}
                  </p>
                </div>
              )}
              <div>
                <p className="text-text-secondary">Added to Tracker</p>
                <p className="text-text-primary">{dayjs(caseData.created_at).format('MMM D, YYYY')}</p>
              </div>
            </div>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            className="bg-surface border border-border rounded-lg p-6"
          >
            <h2 className="font-display text-xl font-bold text-text-primary mb-4">Case Timeline</h2>
            <CaseTimeline events={events} />
          </motion.div>

          {caseData.sources?.length > 0 && (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3 }}
              className="bg-surface border border-border rounded-lg p-6"
            >
              <h2 className="font-display text-xl font-bold text-text-primary mb-4">News Sources</h2>
              <div className="space-y-2">
                {caseData.sources.map((source, i) => (
                  <a
                    key={i}
                    href={source.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="flex items-center justify-between p-3 rounded-lg hover:bg-background transition-colors group"
                  >
                    <div className="flex-1 min-w-0 mr-4">
                      <p className="text-text-primary text-sm truncate group-hover:text-primary transition-colors">
                        {source.title || source.url}
                      </p>
                      <p className="text-text-secondary text-xs">{source.source} • {source.date ? dayjs(source.date).format('MMM D, YYYY') : ''}</p>
                    </div>
                    <span className="text-text-secondary text-xs shrink-0">Open →</span>
                  </a>
                ))}
              </div>
            </motion.div>
          )}
        </div>

        <div className="space-y-6">
          <motion.div
            initial={{ opacity: 0, x: 10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.2 }}
          >
            <RTIGenerator caseId={caseData.id} caseTitle={caseData.title} />
          </motion.div>

          <motion.div
            initial={{ opacity: 0, x: 10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.3 }}
          >
            <SubscriptionForm caseId={caseData.id} caseTitle={caseData.title} />
          </motion.div>

          <div className="bg-surface border border-border rounded-lg p-4">
            <p className="text-text-secondary text-xs">
              Found incorrect information?{' '}
              <button onClick={() => setShowReportModal(true)} className="text-primary hover:underline">
                Report an issue
              </button>
            </p>
          </div>
          <ReportIssueModal
            caseId={caseData.id}
            isOpen={showReportModal}
            onClose={() => setShowReportModal(false)}
          />
        </div>
      </div>
    </div>
  )
}
