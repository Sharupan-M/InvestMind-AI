import { formatDateTime } from '../../utils/format.js'
import { DataStatusBadge } from '../Badges.jsx'
import { NewsList } from '../news/NewsItems.jsx'
import { Card, CardHeader } from '../ui.jsx'
import CaseCard from './CaseCard.jsx'
import OutlookCard from './OutlookCard.jsx'
import { KeyFindings, OpenQuestions, VerdictCard } from './VerdictCard.jsx'

// One saved research run: the Judge first, then the two cases it weighed.
export default function ReportView({ saved }) {
  const { report } = saved
  const amountUnit = report.analysis.amount_unit
  const models = [...new Set(
    [report.bull.model_used, report.bear.model_used, report.judge.model_used].filter(Boolean),
  )]

  return (
    <div className="space-y-6">
      <p className="flex flex-wrap items-center gap-x-2 gap-y-1 text-xs text-slate-500">
        <span className="font-medium text-slate-700">Run #{saved.id}</span>
        <span className="text-slate-300">·</span>{formatDateTime(saved.created_at)}
        {models.length > 0 && <><span className="text-slate-300">·</span>{models.join(', ')}</>}
        <span className="text-slate-300">·</span>Data at the time
        <DataStatusBadge status={report.analysis.data_status} />
      </p>

      <VerdictCard judge={report.judge} />
      <OutlookCard judge={report.judge} />
      <KeyFindings judge={report.judge} amountUnit={amountUnit} />

      <div className="grid gap-6 xl:grid-cols-2">
        <CaseCard report={report.bull} amountUnit={amountUnit} />
        <CaseCard report={report.bear} amountUnit={amountUnit} />
      </div>

      <NewsUsed news={report.news} />

      <OpenQuestions questions={report.judge.open_questions} />

      <p className="text-center text-xs text-slate-400">
        The verdict says which case the data supports better. The outlook is an AI prediction, not investment advice.
      </p>
    </div>
  )
}

// The news the agents were given for this run, as it was on the day.
// Runs saved before the News Researcher existed have no news (null).
function NewsUsed({ news }) {
  if (!news) return null
  const found = news.items.length > 0
  return (
    <Card>
      <CardHeader title="News and market data the agents used"
        description={found
          ? `Found by the News Researcher with Google Search on ${formatDateTime(news.searched_at)}. Media reports, not audited figures.`
          : news.note} />
      {found && <div className="px-6 py-4"><NewsList items={news.items} /></div>}
    </Card>
  )
}
