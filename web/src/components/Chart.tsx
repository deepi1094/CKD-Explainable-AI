import { useState } from "react";
import { keyStep, mouseOnly, useWidth } from "../lib/hooks";
import type { Point } from "../lib/report";

export interface Series {
  label: string;
  color: string;
  points: Point[];
  dash?: string;
  dots?: boolean;
}

interface Props {
  title: string;
  xLabel: string;
  yLabel: string;
  series: Series[];
  /** Straight reference line between two points. */
  reference?: { label: string; from: Point; to: Point };
  height?: number;
}

const M = { top: 12, right: 14, bottom: 46, left: 46 };
const TICKS = [0, 0.25, 0.5, 0.75, 1];
const pct = (v: number) => `${Math.round(v * 100)}%`;

/** Line chart on two 0 to 100% axes, with a crosshair readout. */
export function PercentChart({ title, xLabel, yLabel, series, reference, height = 340 }: Props) {
  const [box, width] = useWidth<HTMLDivElement>();
  const [at, setAt] = useState<number | null>(null);
  const w = Math.max(0, width - M.left - M.right);
  const h = height - M.top - M.bottom;
  const x = (v: number) => M.left + v * w;
  const y = (v: number) => M.top + (1 - v) * h;
  const closest = (points: Point[], value: number) =>
    points.reduce((a, b) => (Math.abs(b[0] - value) < Math.abs(a[0] - value) ? b : a));

  const readout =
    at === null
      ? `Up: ${yLabel.toLowerCase()}. ${reference ? reference.label : ""}`
      : series
          .map((s) => {
            const [a, b] = closest(s.points, at);
            return `${s.label}: ${pct(b)} at ${pct(a)}.`;
          })
          .join(" ");

  return (
    <figure className="chart" style={{ margin: 0 }}>
      <figcaption>
        <h3>{title}</h3>
        <ul className="key" style={{ margin: "0.6rem 0" }}>
          {series.map((s) => (
            <li key={s.label}>
              <svg width="26" height="10" aria-hidden="true">
                <line x1="0" x2="26" y1="5" y2="5" stroke={s.color} strokeWidth="3" strokeDasharray={s.dash} />
              </svg>
              {s.label}
            </li>
          ))}
        </ul>
      </figcaption>
      <div ref={box}>
        {width > 0 && (
          <svg
            width={width}
            height={height}
            role="slider"
            tabIndex={0}
            aria-label={`${title}. ${yLabel} against ${xLabel}.`}
            aria-valuemin={0}
            aria-valuemax={100}
            aria-valuenow={Math.round((at ?? 0) * 100)}
            aria-valuetext={readout}
            onKeyDown={(event) => {
              const next = keyStep(event.key, Math.round((at ?? 0) * 100), 100);
              if (next === null) return;
              event.preventDefault();
              setAt(next / 100);
            }}
            onBlur={() => setAt(null)}
            onPointerMove={(event) => {
              const left = event.currentTarget.getBoundingClientRect().left;
              setAt(Math.min(1, Math.max(0, (event.clientX - left - M.left) / w)));
            }}
            onPointerLeave={mouseOnly(() => setAt(null))}
          >
            {TICKS.map((t) => (
              <g key={t}>
                <line className="grid" x1={M.left} x2={M.left + w} y1={y(t)} y2={y(t)} />
                <text x={M.left - 8} y={y(t) + 4} textAnchor="end">{pct(t)}</text>
                <text x={x(t)} y={M.top + h + 18} textAnchor="middle">{pct(t)}</text>
              </g>
            ))}
            <line className="axis" x1={M.left} x2={M.left + w} y1={y(0)} y2={y(0)} />
            <text x={M.left + w / 2} y={height - 6} textAnchor="middle">{xLabel}</text>
            {reference && (
              <line
                x1={x(reference.from[0])} y1={y(reference.from[1])}
                x2={x(reference.to[0])} y2={y(reference.to[1])}
                stroke="#42533e" strokeWidth="1"
              />
            )}
            {series.map((s) => (
              <g key={s.label}>
                <polyline
                  points={s.points.map(([a, b]) => `${x(a)},${y(b)}`).join(" ")}
                  fill="none" stroke={s.color} strokeWidth="2.5" strokeLinejoin="round" strokeDasharray={s.dash}
                />
                {s.dots && s.points.map(([a, b]) => (
                  <circle key={a} cx={x(a)} cy={y(b)} r="5" fill={s.color} stroke="#ffefae" strokeWidth="2" />
                ))}
                {at !== null && (() => {
                  const [a, b] = closest(s.points, at);
                  return <circle cx={x(a)} cy={y(b)} r="5" fill={s.color} stroke="#ffefae" strokeWidth="2" />;
                })()}
              </g>
            ))}
            {at !== null && (
              <line x1={x(at)} x2={x(at)} y1={M.top} y2={M.top + h} stroke="#42533e" strokeWidth="1" opacity="0.5" />
            )}
          </svg>
        )}
      </div>
      <p className="chart-readout" aria-hidden="true">{readout}</p>
    </figure>
  );
}
