import raw from "@artifacts/report.json";

export interface Interval {
  value: number;
  low: number;
  high: number;
}

export interface Confusion {
  tp: number;
  fp: number;
  fn: number;
  tn: number;
  sensitivity: number | null;
  specificity: number | null;
  precision: number | null;
  npv: number | null;
}

export type Point = [number, number];

export interface Model {
  label: string;
  cv_pr_auc: number;
  threshold: number;
  test: { pr_auc: Interval; roc_auc: Interval; brier: Interval };
  test_at_threshold: Confusion;
  test_at_half: Confusion;
  curves: { roc: Point[]; pr: Point[] };
  calibration: { predicted: number; observed: number; n: number }[];
  calibration_fit: { slope: number; intercept: number };
  us_adults: { sensitivity: number; specificity: number; held: number };
  importance: Record<string, number>;
}

interface FeatureBase {
  name: string;
  label: string;
  group: string;
  /** Contribution when the answer is not known. */
  missing: number;
  /** Contribution at each step, or for each level. */
  points: number[];
}

export interface NumberFeature extends FeatureBase {
  kind: "number";
  unit: string;
  step: number;
  min: number;
  max: number;
  limits: [number, number];
  /** Numbers past these ends score like the end itself. */
  scored: [number, number];
  median: number;
  p05: number;
  p95: number;
  histogram: { counts: number[]; edges: number[] };
}

export interface ChoiceFeature extends FeatureBase {
  kind: "choice";
  levels: string[];
  shares: number[];
}

export type Feature = NumberFeature | ChoiceFeature;

export interface Scorecard {
  base: number;
  features: Feature[];
}

/** 0 none, 1 albumin, 2 filtration, 3 both. */
export type Marker = 0 | 1 | 2 | 3;
/** The last number points into report.age_bands. */
export type Person = [risk: number, marker: Marker, band: number];

export interface Subgroup extends Confusion {
  attribute: string;
  level: string;
  n: number;
  positives: number;
  roc_auc: number | null;
  sensitivity_range: [number, number] | null;
  specificity_range: [number, number] | null;
}

export interface Report {
  version: string;
  generated: string;
  served: string;
  target_sensitivity: number;
  cohort: {
    merged: number;
    adults: number;
    measured: number;
    already_told: number;
    eligible: number;
    positive: number;
    low_filtration: number;
    high_albumin: number;
    both: number;
    weighted_prevalence: number;
    split: { train: number; validation: number; test: number };
  };
  models: Record<string, Model>;
  original: {
    published: { label: string; pr_auc: number; roc_auc: number; sensitivity: number }[];
    reproduced: Model["test"];
    curves: Model["curves"];
    at_half: Confusion;
    difference: Record<"pr_auc" | "roc_auc", { delta: number; low: number; high: number }>;
  };
  feature_steps: { label: string; pr_auc: number; sd: number }[];
  subgroups: Subgroup[];
  age_bands: string[];
  people: Person[];
  scorecard: Scorecard;
}

export const report = raw as unknown as Report;

const served = report.models[report.served];
if (!served) throw new Error(`report.json has no model named ${report.served}`);
export const servedModel: Model = served;

/** Recommended cut-off. Training puts it on the slider's 0.1% steps. */
export const RECOMMENDED = served.threshold;
