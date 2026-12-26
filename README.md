# Explainable AI for chronic kidney disease

How well can kidney trouble be suspected from things a clinic can ask or measure, without a blood or urine test? And can the model say exactly why?

This project answers both with public CDC survey data (NHANES, August 2021 to August 2023), a model whose explanations are exact, and an interactive dashboard.

**[Open the live dashboard](https://ckd-explainable-ai-imbnvfjknegkvdhrbh46z8.streamlit.app/)**

![The filter: Test people as dots above and below a membrane](docs/images/filter.png)

> For research and teaching only. It does not diagnose anyone and must not guide care.

## Results

Measured on 806 held-out adults who had not been told of kidney disease. Ranges are 95%.

| Model | PR-AUC | ROC-AUC | Cases found | Cut-off |
|---|---|---|---:|---:|
| First version, logistic regression (rebuilt) | 0.366 (0.305 to 0.454) | 0.752 (0.703 to 0.799) | 10% | 50% |
| **Additive logistic (used)** | 0.495 (0.414 to 0.581) | 0.819 (0.774 to 0.857) | 88% | 10.1% |
| Random forest | 0.498 (0.416 to 0.585) | 0.832 (0.792 to 0.867) | 86% | 12.0% |
| Gradient boosting | 0.501 (0.420 to 0.586) | 0.829 (0.784 to 0.865) | 88% | 10.0% |

Read these with care:

- **People who already knew are left out.** 189 people had been told of kidney disease. Finding them again is easy and useless, and with them included the PR-AUC reads 0.540.
- **Most of the jump in cases found is the cut-off.** With as many false alarms as the new model, the first version would have found 77%. Better inputs account for the rest: PR-AUC rose by 0.128 (95% range 0.054 to 0.198).
- **72% of the people the model flags have no marker.**
- **It works unevenly by age.** It finds 26% of cases under 40. From 70 it finds 99%, but by flagging nearly everyone.
- **Expect less on new people.** Cross-validated PR-AUC is 0.425. Age alone reaches 0.322.
- **Weighted to US adults,** it would find 84% of cases and flag 40% of everyone.

The three new models tie in cross-validation. The additive one is used because each prediction splits exactly into one effect per answer. See the [model card](docs/model-card.md).

## The dashboard

| | |
|---|---|
| ![A form whose answers colour the pads of a dipstick](docs/images/person.png) | ![A curve of what the model learned about age](docs/images/drivers.png) |
| **Try a person.** Each pad shows what one answer does to the risk. | **What drives it.** The curves are the whole model. |

The design takes the kidney's own job as its idea. The cut-off is the pore size of a filter: move it and people pass through or are held back. All scoring happens in the browser, so answers never leave the page.

## Run it

Needs Python 3.12 or newer. Node 20.19 or newer is needed only to change the dashboard.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"   # or `uv sync --extra dev` for the exact locked versions
ckd-xai serve            # dashboard and API on http://127.0.0.1:8000
```

The trained model and the built dashboard are in the repository. To rebuild them:

```bash
ckd-xai download         # about 13 MB from the CDC
ckd-xai train            # about one minute
cd web && npm ci && npm run build
```

Other ways in:

- `streamlit run dashboard/app.py` runs what the live site runs.
- `make test`, `make e2e` and `make lint` run every check that CI runs. `make e2e` needs Chrome.
- `http://127.0.0.1:8000/docs` describes the API.

```bash
curl -X POST http://127.0.0.1:8000/api/v1/assess \
  -H 'content-type: application/json' \
  -d '{"age": 74, "sex": "Female", "diabetes": "Yes", "systolic": 152}'
```

## Structure

```text
src/ckd_xai/        Python package
  data/             download, cohort and target, feature registry, split
  modeling/         pipelines, training, evaluation, explanations, scorecard export
  serving/          prediction service and HTTP API
  cli.py            ckd-xai download | train | serve
web/                dashboard source (React, TypeScript)
dashboard/          Streamlit host and the built page
artifacts/          trained model, report and test cases written by training
tests/              Python tests
docs/               model card and architecture
archive/v1/         results and reports of the first version
```

[How the parts fit together](docs/architecture.md)

## What counts as a case

A person is positive when, on the one survey visit, eGFR is below 60 mL/min/1.73 m² (2021 CKD-EPI equation) or the urine albumin to creatinine ratio is 30 mg/g or more. Of 5,327 adults studied, 815 were. Chronic kidney disease needs such findings to last three months or more, which a single visit cannot show.

## Data and credits

- [NHANES August 2021 to August 2023](https://wwwn.cdc.gov/nchs/nhanes/continuousnhanes/default.aspx?Cycle=2021-2023), CDC National Center for Health Statistics.
- Colours: Sanzo Wada, *A Dictionary of Color Combinations*, no. 336.
- Typefaces: Hepta Slab and Atkinson Hyperlegible Next (SIL Open Font License).
