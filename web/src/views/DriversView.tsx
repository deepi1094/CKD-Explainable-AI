import { useState } from "react";
import { EffectCurve } from "../components/EffectCurve";
import { oddsEffect, percent } from "../lib/format";
import { report, servedModel, type ChoiceFeature } from "../lib/report";

const others = Object.entries(report.models).filter(([name]) => name !== report.served);
const share = (name: string) => servedModel.importance[name] ?? 0;
const ranked = [...report.scorecard.features].sort((a, b) => share(b.name) - share(a.name));
const top = share(ranked[0]!.name);

function rank(importance: Record<string, number>, name: string): number {
  return Object.values(importance).filter((v) => v > (importance[name] ?? 0)).length + 1;
}

export function DriversView() {
  const [name, setName] = useState(ranked[0]!.name);
  const feature = ranked.find((f) => f.name === name)!;

  return (
    <div className="page">
      <header>
        <h1>What the model leans on</h1>
        <p className="lede">
          The model adds up one effect per answer, so these curves are the whole model and not an
          approximation of it. They show patterns in the survey. They do not show causes.
        </p>
      </header>
      <div className="drivers">
        <section aria-labelledby="share-title">
          <h2 id="share-title" className="section-head">Share of the prediction</h2>
          <ul className="driver-list">
            {ranked.map((f) => (
              <li key={f.name}>
                <button type="button" aria-pressed={f.name === name} onClick={() => setName(f.name)}>
                  <span>{f.label}</span>
                  <span>{percent(share(f.name))}</span>
                  <span className="bar" style={{ transform: `scaleX(${share(f.name) / top})` }} />
                </button>
              </li>
            ))}
          </ul>
        </section>
        <section className="driver-detail" aria-labelledby="effect-title">
          <h2 id="effect-title">{feature.label}</h2>
          <p>
            {others
              .map(([, m]) => `${m.label} ranks it ${rank(m.importance, name)} of ${ranked.length}`)
              .join(". ")}
            . This model ranks it {rank(servedModel.importance, name)}.
          </p>
          {feature.kind === "number" ? (
            <EffectCurve key={feature.name} feature={feature} />
          ) : (
            <LevelBars feature={feature} />
          )}
          {feature.name === "high_cholesterol" && (
            <p className="hint">
              High cholesterol and its medicine go together, so read the two effects as a pair.
            </p>
          )}
          {feature.name === "waist" && (
            <p className="hint">
              Waist and body mass index carry much of the same information, so read them as a pair.
            </p>
          )}
        </section>
      </div>
    </div>
  );
}

function LevelBars({ feature }: { feature: ChoiceFeature }) {
  const reach = Math.max(0.7, ...feature.points.map(Math.abs));
  return (
    <div className="level-bars">
      {feature.levels.map((level, i) => {
        const part = feature.points[i]!;
        const wide = (Math.abs(part) / reach) * 50;
        return (
          <div key={level}>
            <p>
              <span><b>{level}</b>, {percent(feature.shares[i]!)} of people</span>
              <b>odds {oddsEffect(part)}</b>
            </p>
            <div className="track">
              <div
                className="fill"
                style={{
                  width: `${wide}%`,
                  left: part >= 0 ? "50%" : `${50 - wide}%`,
                  background: part >= 0 ? "var(--pink)" : "var(--olive)",
                }}
              />
            </div>
          </div>
        );
      })}
      <p className="hint">Bars to the right raise the odds. Bars to the left lower them.</p>
    </div>
  );
}
