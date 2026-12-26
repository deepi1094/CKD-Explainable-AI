import { count, percent } from "../lib/format";
import { report, servedModel } from "../lib/report";

const { cohort } = report;
const young = report.subgroups.find((g) => g.attribute === "Age");
const FLOW = [
  { n: cohort.merged, text: "people in the survey files, August 2021 to August 2023" },
  { n: cohort.adults, text: "of them are adults aged 18 and over" },
  { n: cohort.measured, text: "had both kidney markers measured" },
  { n: cohort.eligible, text: "had not been told of kidney disease and were not pregnant" },
  { n: cohort.positive, text: "had at least one marker out of range" },
];

export function MethodView() {
  return (
    <div className="page">
      <header>
        <h1>How it was made, and where it stops</h1>
        <p className="lede">
          The question: how well can kidney trouble be suspected from things a clinic can ask or
          measure without blood or urine?
        </p>
      </header>

      <section>
        <h2 className="section-head">Who was studied</h2>
        <ol className="flow">
          {FLOW.map((step) => (
            <li key={step.text}>
              <span><b>{count(step.n)}</b> {step.text}</span>
              <i style={{ width: `${(step.n / cohort.merged) * 100}%` }} />
            </li>
          ))}
        </ol>
        <p style={{ marginTop: "1rem" }}>
          {count(cohort.already_told)} people already knew of kidney disease. Finding them again would
          flatter the model, so they are left out. After applying the survey weights to everyone
          measured, about {percent(cohort.weighted_prevalence, 1)} of US
          adults would have a marker out of range on a single visit.
        </p>
      </section>

      <div className="columns">
        <section className="prose">
          <h2>What counts as a marker</h2>
          <ul>
            <li>
              Filtration rate (eGFR) below 60 mL/min/1.73 m², from creatinine with the 2021 CKD-EPI
              equation: {count(cohort.low_filtration)} people.
            </li>
            <li>
              Urine albumin to creatinine ratio of 30 mg/g or more: {count(cohort.high_albumin)}{" "}
              people.
            </li>
            <li>{count(cohort.both)} people had both.</li>
          </ul>
          <p>
            Chronic kidney disease needs these to last three months or more. The survey saw each
            person once, so a marker here is a reason to test again and not a diagnosis.
          </p>
        </section>
        <section className="prose">
          <h2>How the model was tested</h2>
          <ul>
            <li>
              {count(cohort.split.train)} people trained it, {count(cohort.split.validation)} checked
              it and {count(cohort.split.test)} were kept for the final test.
            </li>
            <li>
              Settings and the cut-off were chosen on training people only. The cut-off aims to find{" "}
              {percent(report.target_sensitivity)} of cases.
            </li>
            <li>Kidney blood and urine results never enter the model.</li>
            <li>
              Age and sex do. They are also part of the eGFR equation, so some of their effect is
              built into the definition.
            </li>
          </ul>
        </section>
        <section className="prose">
          <h2>What to be careful about</h2>
          <ul>
            <li>
              {percent(1 - (servedModel.test_at_threshold.precision ?? 0))} of the people it holds
              back have no marker.
            </li>
            <li>
              It finds only {percent(young?.sensitivity ?? null)} of cases in people aged{" "}
              {young?.level}.
            </li>
            <li>Ages over 80 are recorded as 80 in the survey.</li>
            <li>Medical history is what people remember being told.</li>
            <li>It has only been tested on this survey, not in another country or clinic.</li>
            <li>The scores do not use the survey weights. Only the national figure does.</li>
          </ul>
        </section>
        <section className="prose">
          <h2>Sources</h2>
          <ul>
            <li>
              <a href="https://wwwn.cdc.gov/nchs/nhanes/continuousnhanes/default.aspx?Cycle=2021-2023" target="_blank" rel="noreferrer">
                NHANES August 2021 to August 2023
              </a>
              , CDC National Center for Health Statistics.
            </li>
            <li>Inker et al., New England Journal of Medicine, 2021, for the eGFR equation.</li>
            <li>Colours: Sanzo Wada, A Dictionary of Color Combinations, no. 336.</li>
          </ul>
        </section>
      </div>
    </div>
  );
}
