import { useState } from "react";
import { oddsEffect, trimNumber } from "../lib/format";
import { keyStep, mouseOnly, useWidth } from "../lib/hooks";
import type { NumberFeature } from "../lib/report";

const M = { top: 14, right: 16, bottom: 48, left: 58 };
const HEIGHT = 400;
const RUG = 54;
const RATIOS = [0.25, 0.5, 1, 2, 4, 8];

function niceTicks(min: number, max: number): number[] {
  const rough = (max - min) / 6;
  const size = 10 ** Math.floor(Math.log10(rough));
  const unit = [1, 2, 5, 10].map((m) => m * size).find((u) => u >= rough) ?? rough;
  const ticks: number[] = [];
  for (let t = Math.ceil(min / unit) * unit; t <= max + 1e-9; t += unit) ticks.push(t);
  return ticks;
}

/** What the model learned about one number: its value against the change in odds. */
export function EffectCurve({ feature }: { feature: NumberFeature }) {
  const [box, width] = useWidth<HTMLDivElement>();
  const [index, setIndex] = useState<number | null>(null);
  const w = Math.max(1, width - M.left - M.right);
  const h = HEIGHT - M.top - M.bottom - RUG;
  const low = Math.min(Math.log(0.5), ...feature.points) - 0.08;
  const high = Math.max(Math.log(2), ...feature.points) + 0.08;
  const x = (v: number) => M.left + ((v - feature.min) / (feature.max - feature.min)) * w;
  const y = (v: number) => M.top + ((high - v) / (high - low)) * h;
  const valueAt = (i: number) => feature.min + i * feature.step;
  const line = feature.points.map((p, i) => `${x(valueAt(i))},${y(p)}`).join(" L");
  const area = `M${x(feature.min)},${y(0)} L${line} L${x(feature.max)},${y(0)} Z`;
  const floor = M.top + h + RUG;
  const tallest = Math.max(...feature.histogram.counts);
  const last = feature.points.length - 1;

  const readout = index === null
    ? "Point at the curve, or focus it and use the arrow keys, to read a value."
    : `${trimNumber(valueAt(index), feature.step)} ${feature.unit}: odds ${oddsEffect(feature.points[index]!)}`;

  return (
    <div className="chart">
      <div ref={box}>
        {width > 0 && (
          <svg
            width={width}
            height={HEIGHT}
            role="slider"
            tabIndex={0}
            aria-label={`Effect of ${feature.label.toLowerCase()} on the odds`}
            aria-valuemin={feature.min}
            aria-valuemax={feature.max}
            aria-valuenow={valueAt(index ?? Math.round((feature.median - feature.min) / feature.step))}
            aria-valuetext={readout}
            onKeyDown={(event) => {
              const from = index ?? Math.round((feature.median - feature.min) / feature.step);
              const next = keyStep(event.key, from, last);
              if (next === null) return;
              event.preventDefault();
              setIndex(next);
            }}
            onPointerMove={(event) => {
              const left = event.currentTarget.getBoundingClientRect().left;
              const share = (event.clientX - left - M.left) / w;
              setIndex(Math.min(last, Math.max(0, Math.round(share * last))));
            }}
            onPointerLeave={mouseOnly(() => setIndex(null))}
            onBlur={() => setIndex(null)}
          >
            <defs>
              <clipPath id="above-one"><rect x="0" y="0" width={width} height={y(0)} /></clipPath>
              <clipPath id="below-one"><rect x="0" y={y(0)} width={width} height={HEIGHT} /></clipPath>
            </defs>
            {RATIOS.filter((r) => Math.log(r) >= low && Math.log(r) <= high).map((r) => (
              <g key={r}>
                <line className={r === 1 ? "axis" : "grid"} x1={M.left} x2={M.left + w} y1={y(Math.log(r))} y2={y(Math.log(r))} />
                <text x={M.left - 8} y={y(Math.log(r)) + 4} textAnchor="end">× {r}</text>
              </g>
            ))}
            <path d={area} fill="#f37f94" clipPath="url(#above-one)" />
            <path d={area} fill="#42533e" opacity="0.62" clipPath="url(#below-one)" />
            <path d={`M${line}`} fill="none" stroke="#793327" strokeWidth="2.5" strokeLinejoin="round" />
            {feature.histogram.counts.map((n, i) => {
              const from = x(Math.max(feature.min, feature.histogram.edges[i]!));
              const to = x(Math.min(feature.max, feature.histogram.edges[i + 1]!));
              const tall = (n / tallest) * (RUG - 16);
              return (
                <rect key={feature.histogram.edges[i]} x={from + 1} width={Math.max(0, to - from - 2)} y={floor - tall} height={tall} fill="#42533e" opacity="0.45" />
              );
            })}
            <line className="axis" x1={M.left} x2={M.left + w} y1={floor} y2={floor} />
            {niceTicks(feature.min, feature.max).map((t) => (
              <text key={t} x={x(t)} y={floor + 18} textAnchor="middle">{trimNumber(t, feature.max - feature.min < 6 ? 0.1 : 1)}</text>
            ))}
            <text x={M.left + w / 2} y={HEIGHT - 6} textAnchor="middle">
              {feature.label}, {feature.unit}. Small bars: people at each value.
            </text>
            {index !== null && (
              <g>
                <line x1={x(valueAt(index))} x2={x(valueAt(index))} y1={M.top} y2={floor} stroke="#42533e" />
                <circle cx={x(valueAt(index))} cy={y(feature.points[index]!)} r="6" fill="#793327" stroke="#ffefae" strokeWidth="2" />
              </g>
            )}
          </svg>
        )}
      </div>
      <p className="chart-readout" aria-hidden="true">{readout}</p>
    </div>
  );
}
