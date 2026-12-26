import type { Feature, Scorecard } from "./report";

/** Numbers are values; choices are level indexes. null means "not known". */
export type Answers = Record<string, number | null>;

export interface Assessment {
  risk: number;
  contributions: Record<string, number>;
}

export const sigmoid = (logOdds: number): number => 1 / (1 + Math.exp(-logOdds));

/** Contribution of one answer. Numbers past the studied range score as the nearest edge. */
export function contribution(feature: Feature, value: number | null | undefined): number {
  if (value == null || !Number.isFinite(value)) return feature.missing;
  const position = feature.kind === "number" ? (value - feature.min) / feature.step : value;
  const last = feature.points.length - 1;
  const index = Math.min(last, Math.max(0, Math.round(position)));
  return feature.points[index] ?? feature.missing;
}

/**
 * Read a typed number. Number() alone accepts "0x20" and "1e2", which nobody means here.
 * A comma is a decimal mark. NaN marks text that is not a number, null an empty box.
 */
export function parseNumber(text: string): number | null {
  const clean = text.trim();
  if (clean === "") return null;
  return /^[+-]?(\d+([.,]\d*)?|[.,]\d+)$/.test(clean) ? Number(clean.replace(",", ".")) : NaN;
}

export function assess(card: Scorecard, answers: Answers): Assessment {
  const contributions: Record<string, number> = {};
  let total = card.base;
  for (const feature of card.features) {
    const part = contribution(feature, answers[feature.name]);
    contributions[feature.name] = part;
    total += part;
  }
  return { risk: sigmoid(total), contributions };
}

export interface Problem {
  feature: string;
  message: string;
}

/** Answers that cannot be right. A risk is not shown until they are fixed. */
export function findProblems(card: Scorecard, answers: Answers): Problem[] {
  const problems: Problem[] = [];
  for (const feature of card.features) {
    const value = answers[feature.name];
    if (feature.kind !== "number" || value == null) continue;
    const [low, high] = feature.limits;
    if (!Number.isFinite(value) || value < low || value > high) {
      problems.push({ feature: feature.name, message: `Enter a number from ${low} to ${high}.` });
    }
  }
  const { systolic, diastolic } = answers;
  if (systolic != null && diastolic != null && systolic <= diastolic) {
    problems.push({
      feature: "diastolic",
      message: "Diastolic has to be lower than systolic. Check the two readings.",
    });
  }
  return problems;
}

/** Says so when a number is scored as the nearest end of the well-studied range. */
export function edgeNote(feature: Feature, value: number | null | undefined): string | null {
  if (feature.kind !== "number" || value == null) return null;
  const [low, high] = feature.scored;
  if (value >= low && value <= high) return null;
  const edge = value < low ? low : high;
  return `Too few people in the study were ${value < low ? "below" : "above"} ${edge}. It is scored as ${edge}.`;
}
