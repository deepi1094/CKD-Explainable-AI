import type { Confusion, Person } from "./report";

const ratio = (a: number, b: number): number | null => (b === 0 ? null : a / b);

export function confusion(people: readonly Person[], threshold: number): Confusion {
  let tp = 0;
  let fp = 0;
  let fn = 0;
  let tn = 0;
  for (const [risk, marker] of people) {
    const flagged = risk >= threshold;
    if (marker > 0) {
      if (flagged) tp++;
      else fn++;
    } else if (flagged) fp++;
    else tn++;
  }
  return {
    tp,
    fp,
    fn,
    tn,
    sensitivity: ratio(tp, tp + fn),
    specificity: ratio(tn, tn + fp),
    precision: ratio(tp, tp + fp),
    npv: ratio(tn, tn + fn),
  };
}
