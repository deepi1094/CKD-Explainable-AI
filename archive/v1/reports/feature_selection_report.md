# Feature Selection Report

## Project Title
Explainable AI for Chronic Kidney Disease (CKD) Classification

## 1. Objective
The objective of feature selection is to identify relevant demographic, diabetes-related, blood-pressure-related, and body-measurement variables for the initial CKD-associated laboratory pattern classification model.

## 2. Selected Predictor Variables

| Variable | Description | Type |
|---|---|---|
| RIDRETH1 | Race and ethnicity category | Categorical |
| DIQ010 | Diabetes status | Categorical |
| BPQ020 | History of high blood pressure | Categorical |
| BPQ080 | History of high cholesterol | Categorical |
| BPQ101D | Cholesterol medication status | Categorical |
| INDFMPIR | Family income-to-poverty ratio | Continuous |
| BMXBMI | Body mass index | Continuous |
| BMXWAIST | Waist circumference | Continuous |

These variables are selected as candidate predictors based on their relevance and availability. Their final suitability will be assessed during preprocessing and model validation.

## 3. Excluded Variables

| Variable | Reason for Exclusion |
|---|---|
| eGFR | Directly used to construct the target |
| URDACT | Directly used to construct the target |
| URXUMA | Component used to calculate urine albumin-to-creatinine ratio |
| URXUCR | Component used to calculate urine albumin-to-creatinine ratio |
| LBXSCR | Used to calculate eGFR |
| RIDAGEYR | Contributes to eGFR calculation; excluded from initial model |
| RIAGENDR | Contributes to eGFR calculation; excluded from initial model |
| DIQ050 | Diabetes follow-up variable with substantial missingness |
| DIQ070 | Diabetes follow-up variable with substantial missingness |
| BPQ030 | Blood-pressure follow-up variable with substantial missingness |
| BPQ150 | Blood-pressure medication follow-up variable with substantial missingness |
| BMXWT | Not included in the initial predictor set |
| BMXHT | Not included in the initial predictor set |

## 4. Missing Value Considerations

- Missing values will not automatically be replaced with zero.
- Special response codes such as 7 and 9 will be handled according to the NHANES codebook.
- Follow-up questionnaire variables may contain structural missingness due to skip patterns.
- Missingness will be assessed before selecting an appropriate imputation strategy.

## 5. Target Leakage Prevention

The candidate target `CKD_Pattern` is constructed using eGFR and urine albumin-to-creatinine ratio (ACR).

Therefore, variables directly used to calculate these markers will not be included as predictors. This prevents the model from learning the target through information already embedded in its construction.

Age and sex are excluded from the initial model because they contribute to the eGFR calculation. Their influence may be evaluated separately in a sensitivity analysis.

## 6. Important Scientific Limitation

NHANES 2021–2023 is cross-sectional data. A single measurement of eGFR or ACR cannot establish CKD chronicity, which requires evidence of kidney abnormalities persisting for at least three months.

Therefore, the target represents a CKD-associated laboratory pattern and should not be interpreted as a confirmed clinical CKD diagnosis.

## 7. Current Status

Feature inspection completed. Candidate predictors identified. Final preprocessing, missing-value treatment, and model validation remain pending.