import { formatDateTime } from '../../utils/format.js'
import { DataStatusBadge } from '../Badges.jsx'
import CaseCard from './CaseCard.jsx'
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
      <KeyFindings judge={report.judge} amountUnit={amountUnit} />

      <div className="grid gap-6 xl:grid-cols-2">
        <CaseCard report={report.bull} amountUnit={amountUnit} />
        <CaseCard report={report.bear} amountUnit={amountUnit} />
      </div>

      <OpenQuestions questions={report.judge.open_questions} />

      <p className="text-center text-xs text-slate-400">
        The verdict says which case the data supports better. It is not a recommendation to buy, sell or hold.
      </p>
    </div>
  )
}
