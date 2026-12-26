import { useId, useMemo, useState } from "react";
import { inHundred, oddsEffect, percent, trimNumber } from "../lib/format";
import { report, type ChoiceFeature, type Feature, type NumberFeature } from "../lib/report";
import { assess, edgeNote, findProblems, parseNumber, sigmoid, type Answers } from "../lib/scoring";

const card = report.scorecard;
const GROUPS = [...new Set(card.features.map((f) => f.group))];
const GROUP_TITLES: Record<string, string> = {
  About: "About the person",
  Measured: "Measured without a needle",
  History: "What a doctor has told them",
};

const TYPICAL: Answers = Object.fromEntries(
  card.features.map((f) => [
    f.name,
    f.kind === "number" ? f.median : f.shares.indexOf(Math.max(...f.shares)),
  ]),
);
const EXAMPLES: { label: string; answers: Answers }[] = [
  { label: "Typical adult", answers: TYPICAL },
  {
    label: "Healthy at 28",
    answers: { ...TYPICAL, age: 28, bmi: 23, waist: 80, systolic: 112, diastolic: 70, pulse: 64 },
  },
  {
    label: "74, with diabetes and high pressure",
    answers: {
      ...TYPICAL, age: 74, bmi: 31, waist: 108, systolic: 152, diastolic: 78, pulse: 76,
      hypertension: 1, diabetes: 2, high_cholesterol: 1, cholesterol_medicine: 1, smoking: 1,
    },
  },
];

export function PersonView({ cut }: { cut: number }) {
  const [answers, setAnswers] = useState<Answers>(TYPICAL);
  // Bumped when a whole example is loaded, so every pad develops again.
  const [dip, setDip] = useState(0);
  const { risk, contributions } = useMemo(() => assess(card, answers), [answers]);
  const problems = findProblems(card, answers);
  // Without these two a number would describe nobody. The API asks for them as well.
  const needed = ["age", "sex"].filter((name) => answers[name] == null);
  const typical = sigmoid(card.base);
  const strongest = card.features
    .map((f) => ({ feature: f, part: contributions[f.name] ?? 0 }))
    .filter(({ feature }) => answers[feature.name] != null)
    .sort((a, b) => Math.abs(b.part) - Math.abs(a.part))
    .slice(0, 4);
  const unknown = card.features.filter((f) => answers[f.name] == null).length;

  const set = (name: string, value: number | null) =>
    setAnswers((current) => ({ ...current, [name]: value }));
  const load = (next: Answers) => {
    setAnswers(next);
    setDip((n) => n + 1);
  };

  return (
    <div className="page">
      <header>
        <h1>Dip the stick for one person</h1>
        <p className="lede">
          Each pad shows what one answer does to the risk. Pink raises it, olive lowers it, and a
          deeper colour means a stronger effect. Everything is worked out in this page and nothing
          is sent or saved.
        </p>
        <div className="button-row" style={{ marginTop: "1.2rem" }}>
          {EXAMPLES.map((example) => (
            <button key={example.label} type="button" className="button" onClick={() => load(example.answers)}>
              {example.label}
            </button>
          ))}
          <button type="button" className="button" onClick={() => load({})}>
            Clear all answers
          </button>
        </div>
      </header>

      <div className="person">
        <form onSubmit={(event) => event.preventDefault()}>
          {GROUPS.map((group) => (
            <fieldset className="stick-group" key={group}>
              <legend>
                <span>{GROUP_TITLES[group] ?? group}</span>
              </legend>
              {card.features
                .filter((f) => f.group === group)
                .map((feature) => (
                  <Row
                    key={feature.name}
                    feature={feature}
                    value={answers[feature.name] ?? null}
                    part={contributions[feature.name] ?? 0}
                    problem={problems.find((p) => p.feature === feature.name)?.message}
                    order={card.features.indexOf(feature)}
                    dip={dip}
                    onChange={(value) => set(feature.name, value)}
                  />
                ))}
            </fieldset>
          ))}
        </form>

        <aside className="reading" aria-label="Reading">
          {problems.length > 0 ? (
            <>
              <h2>No reading yet</h2>
              <p>
                {problems.length === 1 ? "One answer needs" : `${problems.length} answers need`}{" "}
                correcting before a risk can be shown.
              </p>
            </>
          ) : needed.length > 0 ? (
            <>
              <h2>No reading yet</h2>
              <p>Give the {needed.join(" and ")} to see a risk. Other answers can stay unknown.</p>
            </>
          ) : (
            <>
              <div role="status" aria-atomic="true">
              <p className="reading-number">
                {inHundred(risk)} <small>in 100</small>
              </p>
              <p>
                {risk >= cut ? "Held by the filter: " : "Let through by the filter: "}
                {percent(risk, 1)} is {risk >= cut ? "at or above" : "below"} the{" "}
                {percent(cut, 1)} cut-off.
              </p>
              </div>
              <p className="wide-only">
                Of 100 adults with answers like these, the model expects{" "}
                {risk < 0.005 ? "fewer than 1" : `about ${inHundred(risk)}`} to have a kidney marker on one visit. The model starts
                from {percent(typical, 0)} and each answer moves it.
              </p>
              {strongest.length > 0 && (
                <div className="wide-only">
                  <h2 className="minor">Strongest effects on the odds</h2>
                  <ul>
                    {strongest.map(({ feature, part }) => (
                      <li key={feature.name}>
                        {feature.label} <b>{oddsEffect(part)}</b>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
              {unknown > 0 && (
                <p className="hint wide-only">
                  {unknown} {unknown === 1 ? "answer is" : "answers are"} unknown. The model fills
                  each gap with the typical value from training.
                </p>
              )}
            </>
          )}
        </aside>
      </div>
    </div>
  );
}

interface RowProps {
  feature: Feature;
  value: number | null;
  part: number;
  problem: string | undefined;
  order: number;
  dip: number;
  onChange: (value: number | null) => void;
}

function Row({ feature, value, part, problem, order, dip, onChange }: RowProps) {
  const strength = value === null ? 0 : Math.min(1, 0.12 + Math.abs(part) / 0.9);
  const flat = Math.abs(part) < 0.005;
  return (
    <div className="stick-row">
      {feature.kind === "number" ? (
        <NumberQuestion key={dip} feature={feature} value={value} problem={problem} onChange={onChange} />
      ) : (
        <ChoiceQuestion feature={feature} value={value} onChange={onChange} />
      )}
      <div className="stick" aria-hidden="true">
        <div className={value === null ? "pad unknown" : "pad"}>
          <i className="raises" style={{ opacity: part > 0 && !flat ? strength : 0 }} />
          <i className="lowers" style={{ opacity: part < 0 && !flat ? strength : 0 }} />
          <i
            key={feature.kind === "choice" ? `${dip}-${value}` : dip}
            className="wet"
            style={{ "--delay": `${dip === 0 || feature.kind === "number" ? order * 45 : 0}ms` } as React.CSSProperties}
          />
        </div>
      </div>
      <div className="effect">
        {value === null ? (
          "not known"
        ) : problem ? (
          "check this"
        ) : (
          <>
            <b>{flat ? "no change" : oddsEffect(part)}</b>
            {!flat && (part > 0 ? "raises" : "lowers")}
          </>
        )}
      </div>
    </div>
  );
}

interface NumberProps {
  feature: NumberFeature;
  value: number | null;
  problem: string | undefined;
  onChange: (value: number | null) => void;
}

function NumberQuestion({ feature, value, problem, onChange }: NumberProps) {
  const id = useId();
  // The raw text is kept, so half-typed numbers such as "2." are not rewritten.
  const [text, setText] = useState(value === null ? "" : trimNumber(value, feature.step));
  const type = (next: string) => {
    setText(next);
    onChange(parseNumber(next));
  };
  const choose = (next: number) => {
    setText(trimNumber(next, feature.step));
    onChange(next);
  };
  const note = problem ? null : edgeNote(feature, value);
  const slider = value !== null && Number.isFinite(value) ? value : feature.median;

  return (
    <div className="question">
      <div className="question-head">
        <label htmlFor={id}>{feature.label}</label>
        <span className="number-input">
          <input
            id={id}
            inputMode="decimal"
            autoComplete="off"
            placeholder="?"
            value={text}
            aria-invalid={problem ? true : undefined}
            aria-describedby={problem || note ? `${id}-note` : undefined}
            onChange={(event) => type(event.target.value)}
          />
          {feature.unit}
        </span>
      </div>
      <input
        type="range"
        aria-label={`${feature.label}, slider`}
        min={feature.min}
        max={feature.max}
        step={feature.step}
        value={slider}
        onChange={(event) => choose(event.target.valueAsNumber)}
      />
      {(problem || note) && (
        <p className="message" id={`${id}-note`}>
          {problem ?? note}
        </p>
      )}
      {feature.name === "bmi" && <BmiHelper onResult={choose} />}
      {feature.name === "income_ratio" && (
        <p className="hint">Household income divided by the poverty line. 1 is at the line, 5 is five times or more.</p>
      )}
    </div>
  );
}

// "17" on the way to "170" should not set anything.
const believable = (metres: number, kilos: number) =>
  metres >= 1 && metres <= 2.5 && kilos >= 25 && kilos <= 350;

function BmiHelper({ onResult }: { onResult: (bmi: number) => void }) {
  const [height, setHeight] = useState("");
  const [weight, setWeight] = useState("");
  const update = (h: string, w: string) => {
    setHeight(h);
    setWeight(w);
    const metres = (parseNumber(h) ?? NaN) / 100;
    const kilos = parseNumber(w) ?? NaN;
    if (believable(metres, kilos)) {
      onResult(Math.min(100, Math.max(10, Math.round((kilos / metres ** 2) * 10) / 10)));
    }
  };
  return (
    <details>
      <summary>Work it out from height and weight</summary>
      <div className="helper">
        <label className="number-input">
          <span>Height</span>
          <input inputMode="decimal" value={height} onChange={(e) => update(e.target.value, weight)} /> cm
        </label>
        <label className="number-input">
          <span>Weight</span>
          <input inputMode="decimal" value={weight} onChange={(e) => update(height, e.target.value)} /> kg
        </label>
      </div>
      {height && weight && !believable((parseNumber(height) ?? NaN) / 100, parseNumber(weight) ?? NaN) && (
        <p className="message">Use a height from 100 to 250 cm and a weight from 25 to 350 kg.</p>
      )}
    </details>
  );
}

interface ChoiceProps {
  feature: ChoiceFeature;
  value: number | null;
  onChange: (value: number | null) => void;
}

function ChoiceQuestion({ feature, value, onChange }: ChoiceProps) {
  const id = useId();
  return (
    <div className="question" role="radiogroup" aria-labelledby={id}>
      <div className="question-head">
        <span id={id}>{feature.label}</span>
        <button type="button" className="forget" disabled={value === null} onClick={() => onChange(null)}>
          Not known
        </button>
      </div>
      <div className="options">
        {feature.levels.map((level, i) => (
          <label key={level}>
            <input type="radio" name={id} checked={value === i} onChange={() => onChange(i)} />
            {level}
          </label>
        ))}
      </div>
    </div>
  );
}
