import { describe, expect, it } from "vitest";
import { inHundred } from "./format";
import { keyStep } from "./hooks";
import { confusion } from "./metrics";
import { RECOMMENDED, report, servedModel } from "./report";
import { contribution, parseNumber } from "./scoring";

describe("the exported report", () => {
  it("gives the same counts on the filter as in the evidence", () => {
    expect(confusion(report.people, RECOMMENDED)).toMatchObject({
      tp: servedModel.test_at_threshold.tp,
      fp: servedModel.test_at_threshold.fp,
      fn: servedModel.test_at_threshold.fn,
      tn: servedModel.test_at_threshold.tn,
    });
  });

  it("really is flat past the ends it calls scored", () => {
    for (const f of report.scorecard.features) {
      if (f.kind !== "number") continue;
      expect(contribution(f, f.max)).toBeCloseTo(contribution(f, f.scored[1]), 1);
      expect(contribution(f, f.min)).toBeCloseTo(contribution(f, f.scored[0]), 1);
    }
  });

  it("puts every test person in an age band", () => {
    expect(report.people.every(([, , band]) => report.age_bands[band] !== undefined)).toBe(true);
  });
});

describe("small helpers", () => {
  it.each([["", null], [" 60 ", 60], ["2,5", 2.5], ["2.", 2], [".5", 0.5], ["-3", -3]])(
    "reads %j",
    (text, value) => expect(parseNumber(text)).toBe(value),
  );
  it.each(["0x20", "1e2", "6 0", "1,234.5", "abc", ".", "-"])("refuses %j", (text) =>
    expect(parseNumber(text)).toBeNaN(),
  );
  it("never calls a risk zero", () => {
    expect(inHundred(0.001)).toBe("<1");
    expect(inHundred(0.12)).toBe("12");
  });
  it("moves with the keyboard and stops at the ends", () => {
    expect(keyStep("ArrowRight", 5, 5)).toBe(5);
    expect(keyStep("PageDown", 5, 50)).toBe(0);
    expect(keyStep("End", 0, 50)).toBe(50);
    expect(keyStep("a", 0, 50)).toBeNull();
  });
});
