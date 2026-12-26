import { useWidth } from "../lib/hooks";
import type { Interval } from "../lib/report";

export interface IntervalRow {
  label: string;
  interval: Interval;
  strong?: boolean;
}

/** Estimates with their 95% ranges on one shared axis. */
export function IntervalChart({ rows, title }: { rows: IntervalRow[]; title: string }) {
  const [box, width] = useWidth<HTMLDivElement>();
  // Whole tenths around the data, so a retrained model cannot run off the chart.
  const from = Math.floor(Math.min(...rows.map((r) => r.interval.low)) * 10) / 10;
  const to = Math.ceil(Math.max(...rows.map((r) => r.interval.high)) * 10) / 10;
  const rowHeight = 50;
  const height = rows.length * rowHeight + 26;
  const x = (v: number) => 8 + ((v - from) / (to - from)) * (width - 64);
  const ticks = Array.from({ length: Math.round((to - from) / 0.1) + 1 }, (_, i) => from + i * 0.1);
  return (
    <figure className="chart" style={{ margin: 0 }}>
      <figcaption><h3 style={{ marginBottom: "0.8rem" }}>{title}</h3></figcaption>
      <div ref={box}>
        {width > 0 && (
          <svg width={width} height={height} role="img" aria-label={`${title}. ${rows.map((r) => `${r.label}: ${r.interval.value.toFixed(3)}, 95% range ${r.interval.low.toFixed(3)} to ${r.interval.high.toFixed(3)}`).join(". ")}.`}>
            {ticks.map((t) => (
              <g key={t}>
                <line className="grid" x1={x(t)} x2={x(t)} y1="0" y2={height - 24} />
                <text x={x(t)} y={height - 6} textAnchor="middle">{t.toFixed(1)}</text>
              </g>
            ))}
            {rows.map((row, i) => {
              const y = i * rowHeight + 34;
              const color = row.strong ? "#793327" : "#42533e";
              return (
                <g key={row.label}>
                  <text x={8} y={y - 14} className={row.strong ? "halo strong" : "halo"}>{row.label}</text>
                  <line x1={x(row.interval.low)} x2={x(row.interval.high)} y1={y} y2={y} stroke={color} strokeWidth="3" strokeLinecap="round" opacity="0.55" />
                  <circle cx={x(row.interval.value)} cy={y} r="6.5" fill={row.strong ? "#f37f94" : color} stroke={color} strokeWidth="2" />
                  <text x={x(row.interval.high) + 9} y={y + 4} className="halo strong">{row.interval.value.toFixed(3)}</text>
                </g>
              );
            })}
          </svg>
        )}
      </div>
    </figure>
  );
}
