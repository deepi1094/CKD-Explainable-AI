import { useDeferredValue, useMemo, useState } from "react";
import { Sieve } from "../components/Sieve";
import { count, percent } from "../lib/format";
import { confusion } from "../lib/metrics";
import { RECOMMENDED, report } from "../lib/report";

const PRESETS = [
  { value: 0.05, label: "Fine, 5%" },
  { value: RECOMMENDED, label: `Recommended, ${percent(RECOMMENDED, 1)}` },
  { value: 0.5, label: "Coarse, 50%" },
];

export function FilterView({ cut, onCut }: { cut: number; onCut: (cut: number) => void }) {
  const shown = useDeferredValue(cut);
  const [band, setBand] = useState<number | null>(null);
  const people = useMemo(
    () => (band === null ? report.people : report.people.filter((p) => p[2] === band)),
    [band],
  );
  const result = useMemo(() => confusion(people, shown), [people, shown]);
  const total = people.length;
  const positives = result.tp + result.fn;

  return (
    <>
      <section className="filter-stage" aria-labelledby="filter-title">
        <div className="filter-title">
          <h1 id="filter-title">
            The filter holds {count(result.tp + result.fp)} of {count(total)}{" "}
            {band === null ? "people" : `people aged ${report.age_bands[band]}`} and finds{" "}
            {result.tp} of the {positives} with a kidney marker
          </h1>
        </div>
        <Sieve key={band} people={people} cut={shown} result={result} />
      </section>

      <section className="filter-controls">
        <div>
          <div className="cut-head">
            <label htmlFor="cut">Hold back anyone with a risk of at least</label>
            <output htmlFor="cut">{percent(cut, 1)}</output>
          </div>
          <input
            id="cut"
            type="range"
            min={0.01}
            max={0.9}
            step={0.001}
            value={cut}
            aria-valuetext={percent(cut, 1)}
            onChange={(event) => onCut(event.target.valueAsNumber)}
          />
          <div className="button-row" role="group" aria-label="Set the cut-off">
            {PRESETS.map((preset) => (
              <button
                key={preset.label}
                type="button"
                className="button"
                aria-pressed={cut === preset.value}
                onClick={() => onCut(preset.value)}
              >
                {preset.label}
              </button>
            ))}
          </div>
          <p className="band-head" id="band">
            Show people aged
          </p>
          <div className="button-row" role="group" aria-labelledby="band">
            {["All ages", ...report.age_bands].map((label, i) => {
              const value = i === 0 ? null : i - 1;
              return (
                <button
                  key={label}
                  type="button"
                  className="button"
                  aria-pressed={band === value}
                  onClick={() => setBand(value)}
                >
                  {label}
                </button>
              );
            })}
          </div>
          {band !== null && positives < 50 && (
            <p className="hint">
              Only {positives} people in this group have a marker, so these shares are rough. How good
              it is has firmer ones from a larger group.
            </p>
          )}
          <p style={{ marginTop: "1.4rem" }}>
            Each dot is one adult from the test group, never seen in training. Bigger dots carry a
            higher predicted risk. The cut-off sets the size of the pores: open them and more people
            slip through, including some with a marker.
          </p>
        </div>
        <div>
          <ul className="key">
            <li>
              <svg width="16" height="16" aria-hidden="true">
                <circle cx="8" cy="8" r="6.5" fill="#f37f94" stroke="#793327" strokeWidth="1.4" />
              </svg>
              Has a kidney marker
            </li>
            <li>
              <svg width="16" height="16" aria-hidden="true">
                <circle cx="8" cy="8" r="6" fill="none" stroke="#42533e" strokeWidth="1.4" />
              </svg>
              No marker found
            </li>
          </ul>
          <dl className="rates">
            <div>
              <dt>of people with a marker are found (sensitivity)</dt>
              <dd>{percent(result.sensitivity)}</dd>
            </div>
            <div>
              <dt>of people without one are let through (specificity)</dt>
              <dd>{percent(result.specificity)}</dd>
            </div>
            <div>
              <dt>of people held back do have a marker (precision)</dt>
              <dd>{percent(result.precision)}</dd>
            </div>
            <div>
              <dt>of people let through have no marker (negative predictive value)</dt>
              <dd>{percent(result.npv)}</dd>
            </div>
          </dl>
        </div>
      </section>
    </>
  );
}
