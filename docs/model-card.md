# Model card

## Purpose

Estimate the chance that an adult has a CKD-associated kidney marker on a single visit, using only questions and measurements that need no blood or urine. The model is for research and teaching. It is not a screening or diagnostic tool.

## Data

- NHANES August 2021 to August 2023: 11,933 people, 8,153 adults, 5,552 with both kidney markers.
- 5,327 are in scope. Left out are 189 people already told of weak or failing kidneys, and pregnant women, whose markers shift and for whom the eGFR equation was not made. 209 people with no answer about kidney disease, mostly too young to be asked, stay in.
- 815 in scope are positive (15.3%). Among everyone measured, 13.9% are after survey weights.
- Split 3,720 / 801 / 806 for training, validation and test. People are assigned as in the first version, then those out of scope are removed. `tests/test_original_split.py` proves the assignment against the values that version saved.
- `ckd-xai train` warns if a CDC file differs from the ones used here.

## Inputs

Age, sex, income to poverty ratio, smoking, body mass index, waist, systolic and diastolic pressure, pulse, and told histories of high blood pressure, diabetes, high cholesterol, cholesterol medicine, heart disease and stroke.

- **Kidney laboratory values are excluded**, including urea and uric acid. They define or directly reflect the outcome.
- **Race and ethnicity is excluded.** Removing it did not change cross-validated PR-AUC (0.346 with, 0.345 without). It is used only to check the model.
- **Age and sex are included.** The first version left them out because they are terms in the eGFR equation. They are known before any test, so using them leaks nothing at prediction time, but part of their effect does come from the definition of the outcome.

## Model

Logistic regression on a smooth curve per number and a step per category. Missing answers are filled with the training median or most common level. Numbers are limited to the 1st to 99th percentile, because a handful of people at the extremes otherwise bend the curves.

The model has no interactions, so the Shapley value of each input is its own term minus that term's average. Explanations are exact, not sampled.

## Choices and what they were based on

| Choice | Based on |
|---|---|
| Input set, penalties, tree settings | Cross-validation on training people |
| Cut-off, 10.1% | Out-of-fold training predictions, set to find 80% of cases |
| Additive model over the forest and boosting | A tie in cross-validation (0.425, 0.420, 0.426), plus exact explanations |

The two tree models scored slightly higher on the test group, well inside the ranges. Switching to them for that reason would mean choosing on test data.

## Performance

Test group of 806 at the 10.1% cut-off: PR-AUC 0.495, ROC-AUC 0.819, sensitivity 88%, specificity 60%, precision 28%, negative predictive value 96%, Brier score 0.101. Sensitivity on the validation group was 84%. With survey weights, sensitivity is 84% and specificity 67%.

Calibration slope 1.19, intercept 0.23 (perfect is 1 and 0).

Results by group come from out-of-fold predictions for the 3,720 training people. Ranges are 95%.

| Group | Cases | Cases found | Rightly let through |
|---|---:|---:|---:|
| Female | 302 | 76% (71% to 81%) | 60% |
| Male | 268 | 84% (79% to 88%) | 59% |
| 18 to 39 | 62 | 26% (17% to 38%) | 91% |
| 40 to 59 | 123 | 62% (53% to 70%) | 69% |
| 60 to 69 | 146 | 88% (81% to 92%) | 40% |
| 70 and over | 239 | 99% (96% to 100%) | 5% |
| Black | 105 | 87% (79% to 92%) | 53% |
| Mexican American | 31 | 61% (44% to 76%) | 72% |
| Other Hispanic | 49 | 65% (51% to 77%) | 62% |
| Other or multiracial | 69 | 74% (62% to 83%) | 66% |
| White | 316 | 83% (79% to 87%) | 57% |

The smaller groups are too small for firm conclusions.

## Limits

- One visit cannot establish chronic disease.
- History is self-reported, and NHANES records ages over 80 as 80.
- There is no external validation.
- The test group was looked at more than once while the project was built, so its scores may be slightly flattering. The cross-validated scores are the safer guide.
- Training and scores ignore the survey design. Only the national prevalence uses the weights.
- Effects are associations. The effect of cholesterol medicine, for example, says who takes it and not what it does.

## Changed since the first version

- People already told of kidney disease, and pregnant women, are left out.
- Training code is in the repository. It was not before, so results could not be repeated.
- "Refused" (code 7) is treated as missing. Only "don't know" (code 9) was.
- The cut-off is chosen for the task and not left at 50%.
- Every score carries a 95% range.
- The first version's logistic regression was rebuilt and, on its own 834 test people, scores 0.439 against the 0.4395 it published. Its forest and boosting settings were not recorded, so those two are quoted from its results.
