// The four headline measures per kind of company, used by the key figures
// and the charts. Banks are judged on different measures (see backend
// financial_service.py), so they get their own set.
export const KEY_METRICS = {
  standard: ['revenue', 'net_profit', 'net_profit_margin', 'debt_to_equity'],
  bank: ['net_interest_income', 'net_profit', 'cost_to_income', 'loans_to_deposits'],
}
