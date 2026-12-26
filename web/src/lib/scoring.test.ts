import golden from "@artifacts/golden.json";
import { describe, expect, it } from "vitest";
import { report, servedModel } from "./report";
import { confusion } from "./metrics";
import { assess, contribution, findProblems, edgeNote, type Answers } from "./scoring";
import { oddsEffect, percent } from "./format";

const card = report.scorecard;
const feature = (name: string) => card.features.find((f) => f.name === name)!;

describe("scoring", () => {
  it("gives the same risk as the Python model", () => {
    for (const { input, risk } of golden as { input: Answers; risk: number }[]) {
      expect(assess(card, input).risk).toBeCloseTo(risk, 4);
    }
  });

  it("scores numbers past the studied range as the nearest edge", () => {
    const age = feature("age");
    expect(contribution(age, 110)).toBe(contribution(age, 80));
    expect(edgeNote(age, 110)).toContain("scored as 80");
    expect(edgeNote(age, 80)).toBeNull();
  });

  it("treats unknown and unreadable answers as missing", () => {
    const bmi = feature("bmi");
    expect(contribution(bmi, null)).toBe(bmi.missing);
    expect(contribution(bmi, Number.NaN)).toBe(bmi.missing);
  });
});

describe("findProblems", () => {
  it("accepts an empty form", () => expect(findProblems(card, {})).toEqual([]));
  it("reports impossible numbers", () => {
    expect(findProblems(card, { age: 12 })[0]?.feature).toBe("age");
    expect(findProblems(card, { bmi: 5000 })[0]?.feature).toBe("bmi");
  });
  it("reports pressures the wrong way round", () => {
    expect(findProblems(card, { systolic: 80, diastolic: 80 })[0]?.feature).toBe("diastolic");
  });
});

describe("confusion", () => {
  it("matches the Python result at the recommended cut-off", () => {
    const { tp, fp, fn, tn } = servedModel.test_at_threshold;
    expect(confusion(report.people, servedModel.threshold)).toMatchObject({ tp, fp, fn, tn });
  });
  it("has no precision when nobody is flagged", () => {
    expect(confusion(report.people, 1).precision).toBeNull();
    expect(percent(null)).toBe("n/a");
  });
});

it("says odds plainly", () => {
  expect(oddsEffect(0)).toBe("no change");
  expect(oddsEffect(Math.log(2))).toBe("× 2.00");
});
