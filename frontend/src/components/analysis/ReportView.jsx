import { formatDateTime } from '../../utils/format.js'
import { DataStatusBadge } from '../Badges.jsx'
import AnalystCard from './AnalystCard.jsx'
import JudgeCard from './JudgeCard.jsx'

// One saved research run: the Judge first, then the two cases it weighed.
export default function ReportView({ saved }) {
  const { report } = saved
  const amountUnit = report.analysis.amount_unit
  const models = [...new Set(
    [report.bull.model_used, report.bear.model_used, report.judge.model_used].filter(Boolean),
  )]

  return (
    <div className="space-y-6">
      <p className="flex flex-wrap items-center gap-2 text-sm text-slate-500">
        Run {formatDateTime(saved.created_at)}
        {models.length > 0 && <> · {models.join(', ')}</>}
        <> · data at the time:</> <DataStatusBadge status={report.analysis.data_status} />
      </p>

      <JudgeCard judge={report.judge} amountUnit={amountUnit} />

      <div className="grid gap-6 xl:grid-cols-2">
        <AnalystCard report={report.bull} amountUnit={amountUnit} />
        <AnalystCard report={report.bear} amountUnit={amountUnit} />
      </div>
    </div>
  )
}
