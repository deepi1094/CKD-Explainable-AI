export const percent = (value: number | null, digits = 0): string =>
  value === null ? "n/a" : `${(value * 100).toFixed(digits)}%`;

/** A risk as people in a hundred. Never "0", because no risk here is zero. */
export const inHundred = (risk: number): string => String(Math.round(risk * 100) || "<1");

export const count = (value: number): string => value.toLocaleString("en-US");

/** A contribution in log-odds, said as a multiplier of the odds. */
export function oddsEffect(logOdds: number): string {
  const ratio = Math.exp(logOdds);
  if (Math.abs(ratio - 1) < 0.005) return "no change";
  return `× ${ratio >= 10 ? ratio.toFixed(0) : ratio.toFixed(2)}`;
}

export function trimNumber(value: number, step: number): string {
  return value.toFixed(step < 1 ? 1 : 0);
}
