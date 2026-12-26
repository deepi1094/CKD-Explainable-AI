import { describe, expect, it } from "vitest";
import { report } from "./report";
import { makeDots, makeLayout, nearest, seat, settle, step } from "./sieve";

const people = report.people;

describe.each([
  [1280, 560],
  [768, 520],
  [320, 480],
])("filter at %i by %i", (width, height) => {
  const layout = makeLayout(width, height, people.length);

  it.each([0, 0.13, 0.5, 1.01])("seats everyone inside and on the right side at %d", (cut) => {
    const dots = makeDots(people, layout);
    seat(dots, layout, cut);
    settle(dots);
    for (const dot of dots) {
      expect(dot.x).toBeGreaterThanOrEqual(0);
      expect(dot.x).toBeLessThanOrEqual(width);
      expect(dot.y).toBeGreaterThan(0);
      expect(dot.y).toBeLessThan(height);
      expect(dot.y < layout.membrane).toBe(dot.risk >= cut);
    }
    expect(new Set(dots.map((d) => `${d.x.toFixed(2)},${d.y.toFixed(2)}`)).size).toBe(dots.length);
  });

  it("comes to rest, even when the cut-off changes on the way", () => {
    const dots = makeDots(people, layout);
    seat(dots, layout, 0.13);
    for (let i = 0; i < 10; i++) step(dots, layout, 1 / 60);
    seat(dots, layout, 0.4);
    let frames = 0;
    while (step(dots, layout, 1 / 60) && frames < 600) frames++;
    expect(frames).toBeLessThan(600);
    expect(dots.every((d) => d.x === d.targetX && d.y === d.targetY)).toBe(true);
  });
});

it("finds the dot under the pointer, or none", () => {
  const layout = makeLayout(800, 500, people.length);
  const dots = makeDots(people, layout);
  seat(dots, layout, 0.13);
  settle(dots);
  expect(nearest(dots, dots[5]!.x + 1, dots[5]!.y, 10)).toBe(dots[5]);
  expect(nearest(dots, -500, -500, 10)).toBeNull();
});
