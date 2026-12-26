import { PercentChart } from "../components/Chart";
import { IntervalChart } from "../components/IntervalChart";
import { count, percent } from "../lib/format";
import { report, servedModel } from "../lib/report";

const { original, models, cohort } = report;
const others = Object.entries(models).filter(([name]) => name !== report.served);
const gain = original.difference.pr_auc;
const base = report.people.filter(([, marker]) => marker > 0).length / report.people.length;
// What the first version finds when it holds back the same share of people without a marker.
const falseAlarms = 1 - (servedModel.test_at_threshold.specificity ?? 0);
const matched = original.curves.roc.filter(([x]) => x <= falseAlarms).at(-1)?.[1] ?? null;
const caught = servedModel.test_at_threshold.sensitivity ?? 0;
const first = original.at_half.sensitivity ?? 0;
const fromCut = matched === null ? null : (matched - first) / (caught - first);
const us = servedModel.us_adults;
const scores = Object.values(models).map((m) => m.cv_pr_auc);
const apart = Math.max(...scores) - Math.min(...scores);
const slope = servedModel.calibration_fit.slope;
const age = report.subgroups.filter((g) => g.attribute === "Age");
const youngest = age[0]!;
const oldest = age[age.length - 1]!;

export function EvidenceView() {
  const rows = (metric: "pr_auc" | "roc_auc") => [
    { label: "First version, logistic", interval: original.reproduced[metric] },
    { label: `${servedModel.label}, used here`, interval: servedModel.test[metric], strong: true },
    ...others.map(([, m]) => ({ label: m.label, interval: m.test[metric] })),
  ];

  return (
    <div className="page">
      <header>
        <h1>
          It finds {percent(servedModel.test_at_threshold.sensitivity)} of cases. The first version
          found {percent(original.at_half.sensitivity)}
        </h1>
        <p className="lede">
          Both were tested on the same {count(cohort.split.test)} people, none of whom had been told
          of kidney disease. About {percent(fromCut)} of that jump is the cut-off: the first version
          flagged people only above a risk of 50%. Allowed as many false alarms as this one, it
          would have found {percent(matched)}. The better inputs account for the rest.
        </p>
      </header>

      <section>
        <div className="section-head">
          <h2>Telling people apart</h2>
          <p>
            Precision-recall area rose by {gain.delta.toFixed(3)} (95% range {gain.low.toFixed(3)} to{" "}
            {gain.high.toFixed(3)}). Guessing at random would score {base.toFixed(2)} on the first
            chart and 0.50 on the second. Bars show 95% ranges.
          </p>
        </div>
        <div className="columns">
          <IntervalChart title="Precision-recall area" rows={rows("pr_auc")} />
          <IntervalChart title="ROC area" rows={rows("roc_auc")} />
        </div>
        <p style={{ marginTop: "1.4rem" }}>
          The three new models are within {apart.toFixed(3)} of each other in cross-validation on
          training data (
          {Object.values(models).map((m) => `${m.label.toLowerCase()} ${m.cv_pr_auc.toFixed(3)}`).join(", ")}
          ). The additive one is used because it can be explained exactly. On new people, expect a
          precision-recall area nearer {servedModel.cv_pr_auc.toFixed(3)} than{" "}
          {servedModel.test.pr_auc.value.toFixed(3)}.
        </p>
        <p>
          Weighted to represent US adults, it would find {percent(us.sensitivity)} of cases and hold
          back {percent(us.held)} of everyone.
        </p>
      </section>

      <section>
        <div className="columns">
          <PercentChart
            title="Finding cases against false alarms"
            xLabel="People without a marker who are held"
            yLabel="People with a marker who are found"
            series={[
              { label: "Used here", color: "#793327", points: servedModel.curves.roc },
              { label: "First version", color: "#42533e", points: original.curves.roc, dash: "6 5" },
            ]}
            reference={{ label: "Thin line: guessing.", from: [0, 0], to: [1, 1] }}
          />
          <PercentChart
            title="Does a 30% risk mean 30%?"
            xLabel="Risk the model gave"
            yLabel="People who had a marker"
            series={[
              {
                label: "Used here, eight equal groups",
                color: "#793327",
                points: servedModel.calibration.map((b) => [b.predicted, b.observed]),
                dots: true,
              },
            ]}
            reference={{ label: "Thin line: perfect agreement.", from: [0, 0], to: [1, 1] }}
          />
        </div>
        <p style={{ marginTop: "1.4rem" }}>
          The calibration slope is {slope.toFixed(2)}, where 1 is perfect.{" "}
          {slope > 1
            ? "Above 1 means high risks were a little too low and low risks a little too high."
            : "Below 1 means high risks were a little too high and low risks a little too low."}
        </p>
      </section>

      <section>
        <div className="section-head">
          <h2>One cut-off does not suit every age</h2>
          <p>
            At the recommended cut-off the model finds {percent(youngest.sensitivity)} of cases among
            people aged {youngest.level} and {percent(oldest.sensitivity)} among those aged{" "}
            {oldest.level}, where it also holds back nearly everyone. Treat a low risk in a young
            adult with care. Figures come from training people scored by models that had not seen
            them. Small print shows 95% ranges, which are wide for small groups.
          </p>
        </div>
        <div className="scroll-x" tabIndex={0} role="region" aria-label="Results by group">
          <table>
            <thead>
              <tr>
                <th scope="col">Group</th>
                <th scope="col" className="number">People</th>
                <th scope="col" className="number">With a marker</th>
                <th scope="col" className="share-head">Found</th>
                <th scope="col" className="share-head">Rightly let through</th>
                <th scope="col" className="number">ROC area</th>
              </tr>
            </thead>
            <tbody>
              {report.subgroups.map((g) => (
                <tr key={g.attribute + g.level}>
                  <th scope="row">{g.level}</th>
                  <td className="number">{count(g.n)}</td>
                  <td className="number">{count(g.positives)}</td>
                  <td><Share value={g.sensitivity} range={g.sensitivity_range} /></td>
                  <td><Share value={g.specificity} range={g.specificity_range} /></td>
                  <td className="number">{g.roc_auc?.toFixed(2) ?? "n/a"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section>
        <div className="section-head">
          <h2>Where the improvement came from</h2>
          <p>
            Precision-recall area in repeated cross-validation as inputs were added. Dropping race
            and ethnicity costs almost nothing, so the model does not use it.
          </p>
        </div>
        <div className="scroll-x" tabIndex={0} role="region" aria-label="Results by set of inputs">
          <table>
            <thead>
              <tr>
                <th scope="col">Inputs</th>
                <th scope="col" className="number">Average</th>
                <th scope="col" className="number">Spread between folds</th>
              </tr>
            </thead>
            <tbody>
              {report.feature_steps.map((s) => (
                <tr key={s.label}>
                  <th scope="row">{s.label}</th>
                  <td className="number">{s.pr_auc.toFixed(3)}</td>
                  <td className="number">± {s.sd.toFixed(3)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}

function Share({ value, range }: { value: number | null; range: [number, number] | null }) {
  return (
    <span className="share">
      <span>{percent(value)}</span>
      {value !== null && <i style={{ width: `${value * 7}rem` }} />}
      {range && (
        <small>
          {percent(range[0])} to {percent(range[1])}
        </small>
      )}
    </span>
  );
}
