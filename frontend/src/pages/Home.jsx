import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { useCases, useCaseStats } from '../hooks/useCases'
import CaseCard from '../components/CaseCard'
import { formatIncidentTime } from '../utils/formatTime'

function CounterAnimation({ value, label, prefix = '', suffix = '' }) {
  return (
    <div className="text-center">
      <motion.p
        initial={{ opacity: 0, scale: 0.5 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ duration: 0.6, ease: 'easeOut' }}
        className="text-4xl md:text-5xl font-display font-bold text-primary"
      >
        {prefix}{value}{suffix}
      </motion.p>
      <p className="text-text-secondary text-sm mt-1">{label}</p>
    </div>
  )
}

export default function Home() {
  const { data: casesData, isLoading: casesLoading } = useCases({ limit: 6, category: 'case' })
  const { data: newsData, isLoading: newsLoading } = useCases({ limit: 10, category: 'news' })
  const { data: stats } = useCaseStats()

  return (
    <div>
      <section className="relative border-b border-border">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20 md:py-32">
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            className="text-center"
          >
            <h1 className="text-4xl md:text-6xl lg:text-7xl font-display font-bold text-text-primary mb-4 leading-tight">
              عدالت
              <span className="block text-primary">Justice That Doesn't Forget</span>
            </h1>
            <p className="text-text-secondary text-lg md:text-xl max-w-2xl mx-auto mb-10">
              Tracking every GBV and murder case in Pakistan. Holding the system accountable — one case, one RTI, one vote at a time.
            </p>
            <div className="flex gap-4 justify-center">
              <Link to="/cases" className="btn-primary text-lg px-8 py-3">
                Browse Cases
              </Link>
              <Link to="/politicians" className="btn-outline text-lg px-8 py-3">
                Check Voting Records
              </Link>
            </div>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3, duration: 0.6 }}
            className="grid grid-cols-1 md:grid-cols-3 gap-8 max-w-3xl mx-auto mt-16"
          >
            <CounterAnimation
              value={stats?.total_cases || 0}
              label="Items Being Tracked"
            />
            <CounterAnimation
              value={stats?.conviction_rate ?? 0}
              suffix="%"
              label="Conviction Rate"
            />
            <CounterAnimation
              value={stats?.rti_filed || 0}
              label="RTI Requests Filed"
            />
          </motion.div>
        </div>
      </section>

      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
        <div className="flex items-center justify-between mb-8">
          <h2 className="text-2xl md:text-3xl font-display font-bold text-text-primary">
            Case Tracker
          </h2>
          <Link to="/cases?category=case" className="text-primary hover:underline text-sm font-medium">
            View All Cases →
          </Link>
        </div>

        {casesLoading ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {[...Array(6)].map((_, i) => (
              <div key={i} className="case-card p-5 animate-pulse">
                <div className="bg-border h-16 w-16 rounded-lg mb-4" />
                <div className="bg-border h-6 w-3/4 rounded mb-2" />
                <div className="bg-border h-4 w-1/2 rounded mb-3" />
                <div className="bg-border h-4 w-1/3 rounded" />
              </div>
            ))}
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {casesData?.cases?.map((caseItem, i) => (
              <CaseCard key={caseItem.id} case={caseItem} index={i} />
            ))}
          </div>
        )}

        {casesData?.cases?.length === 0 && (
          <div className="text-center py-16">
            <p className="text-text-secondary text-lg">No cases tracked yet. Cases will appear here once scraping begins.</p>
          </div>
        )}
      </section>

      <section className="bg-surface border-y border-border py-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-2xl font-display font-bold text-text-primary">
              Latest Pakistan News
            </h2>
            {!newsLoading && newsData?.total > 0 && (
              <span className="text-text-secondary text-xs font-mono">{newsData.total} articles</span>
            )}
          </div>
          {newsLoading ? (
            <div className="space-y-3">
              {[...Array(5)].map((_, i) => (
                <div key={i} className="animate-pulse bg-background border border-border rounded-lg p-4">
                  <div className="bg-border h-5 w-3/4 rounded mb-2" />
                  <div className="bg-border h-4 w-1/3 rounded" />
                </div>
              ))}
            </div>
          ) : (
            <div className="space-y-3">
              {newsData?.cases?.map((item, i) => (
                <motion.a
                  key={item.id}
                  href={item.sources?.[0]?.url || '#'}
                  target="_blank"
                  rel="noopener noreferrer"
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: i * 0.03 }}
                  className="block bg-background border border-border rounded-lg p-4 hover:border-primary/50 transition-colors group"
                >
                  <div className="flex items-start justify-between gap-4">
                    <div className="flex-1 min-w-0">
                      <p className="text-text-primary text-sm font-medium group-hover:text-primary transition-colors line-clamp-2">
                        {item.title}
                      </p>
                      <div className="flex items-center gap-3 mt-1.5">
                        {item.sources?.[0]?.source && (
                          <span className="text-text-secondary text-xs font-medium uppercase tracking-wider">
                            {item.sources[0].source}
                          </span>
                        )}
                        {formatIncidentTime(item.incident_date) && (
                          <span className="text-text-secondary text-xs font-mono">
                            {formatIncidentTime(item.incident_date)}
                          </span>
                        )}
                      </div>
                    </div>
                    <span className="text-text-secondary text-xs shrink-0 mt-0.5 group-hover:text-primary transition-colors">
                      Open →
                    </span>
                  </div>
                </motion.a>
              ))}
            </div>
          )}
          {!newsLoading && newsData?.cases?.length === 0 && (
            <div className="text-center py-12">
              <p className="text-text-secondary text-sm">No news articles yet. Articles will appear here once the scraper runs.</p>
            </div>
          )}
        </div>
      </section>

      <section className="bg-background border-b border-border py-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div className="text-center p-6">
              <h3 className="font-display text-xl font-bold text-text-primary mb-3">Case Tracker</h3>
              <p className="text-text-secondary text-sm leading-relaxed">
                Automatically scrapes Pakistani news, detects GBV cases, and tracks legal status in real time.
              </p>
            </div>
            <div className="text-center p-6">
              <h3 className="font-display text-xl font-bold text-text-primary mb-3">RTI Automation</h3>
              <p className="text-text-secondary text-sm leading-relaxed">
                Generate and send legally formatted Right to Information requests to police and court authorities.
              </p>
            </div>
            <div className="text-center p-6">
              <h3 className="font-display text-xl font-bold text-text-primary mb-3">Political Accountability</h3>
              <p className="text-text-secondary text-sm leading-relaxed">
                Searchable database of every vote on women's protection and criminal reform laws.
              </p>
            </div>
          </div>
        </div>
      </section>
    </div>
  )
}
