const STATUS_CLASSES = {
  reported: 'status-reported',
  fir_filed: 'status-fir_filed',
  arrested: 'status-arrested',
  trial: 'status-trial',
  verdict: 'status-verdict',
  convicted: 'status-convicted',
  acquitted: 'status-acquitted',
  appeal: 'status-appeal',
  case_closed: 'bg-verdict-green/20 text-verdict-green',
  rti_ignored: 'bg-danger-red/20 text-danger-red',
}

const STATUS_LABELS = {
  reported: 'Reported',
  fir_filed: 'FIR Filed',
  arrested: 'Arrested',
  trial: 'Trial Ongoing',
  verdict: 'Verdict',
  convicted: 'Convicted',
  acquitted: 'Acquitted',
  appeal: 'Appeal',
  case_closed: 'CASE CLOSED',
  rti_ignored: 'RTI IGNORED',
}

export default function StatusBadge({ status, className = '' }) {
  const statusKey = status?.toLowerCase().replace(/\s+/g, '_')
  const label = STATUS_LABELS[statusKey] || status
  const colorClass = STATUS_CLASSES[statusKey] || 'status-reported'

  return (
    <span className={`status-pill ${colorClass} ${className}`}>
      {label}
    </span>
  )
}
