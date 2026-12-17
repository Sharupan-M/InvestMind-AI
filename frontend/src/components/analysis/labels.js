// Plain-language labels for the analysis.
//
// The Judge's verdicts. The verdict says which case
// the DATA supports better; it is never advice to buy, sell or hold.
export const VERDICT = {
  bull_case_stronger: {
    short: 'Bull case stronger',
    long: 'The data supports the Bull case more strongly',
  },
  bear_case_stronger: {
    short: 'Bear case stronger',
    long: 'The data supports the Bear case more strongly',
  },
  balanced: {
    short: 'Balanced',
    long: 'Both cases are about equally supported by the data',
  },
  insufficient_evidence: {
    short: 'Insufficient evidence',
    long: 'There is not enough evidence to judge',
  },
}

// Identity colours (blue / orange), deliberately not green / red: the two
// analysts are two sides of an argument, not "good" and "bad".
export const ROLE = {
  bull: { name: 'Bull Analyst', marker: 'bg-bull', text: 'text-bull', tagline: 'The case for' },
  bear: { name: 'Bear Analyst', marker: 'bg-bear', text: 'text-bear', tagline: 'The case against' },
}

export const FAVOURS = {
  bull: { label: 'Supports Bull', marker: 'bg-bull' },
  bear: { label: 'Supports Bear', marker: 'bg-bear' },
  neither: { label: 'Neutral', marker: 'bg-slate-400' },
}

// The short bullet for a point. Runs saved before the agents wrote
// headlines only have the full text, so its first sentence is used.
export function headlineOf(headline, text) {
  if (headline) return headline
  return text.split(/(?<=[.!?])\s+/)[0]
}
