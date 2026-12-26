# Explainable AI for Chronic Kidney Disease (CKD) Classification

## Missing Value Pattern Analysis

### 1. Objective

The objective of this analysis is to understand the extent and distribution of missing values in the selected modeling dataset before applying any missing-value treatment technique.

### 2. Missing Value Summary

| Variable | Missing Values | Missing Percentage |
|---|---:|---:|
| INDFMPIR | 705 | 12.70% |
| BMXBMI | 56 | 1.01% |
| BMXWAIST | 212 | 3.82% |

INDFMPIR has the highest missing-value percentage among the three selected continuous predictors.

### 3. Missingness Combinations

The dataset contains 5,552 participants.

- 4,666 participants have complete observations across all three variables.
- 886 participants have at least one missing value.

The missingness combinations show that missing values do not occur uniformly across all variables.

### 4. Missingness by Target Class

| Variable | Class 0 Missing (%) | Class 1 Missing (%) |
|---|---:|---:|
| INDFMPIR | 12.23 | 14.96 |
| BMXBMI | 0.83 | 1.90 |
| BMXWAIST | 3.22 | 6.74 |

Missingness percentages are higher in Class 1 for all three variables. This observation requires further investigation and does not independently establish the missing-data mechanism or prove bias.

### 5. Initial Observations

1. INDFMPIR requires particular attention because its missingness is relatively high.
2. BMXBMI has very low missingness.
3. BMXWAIST has a moderate level of missingness.
4. Missingness differs between the two target classes.
5. Complete-case deletion could remove 886 participants and reduce the available modeling sample.

### 6. Proposed Missing Value Treatment

The following strategies will be evaluated:

- Continuous variables: median imputation.
- Categorical variables: most-frequent imputation after verifying special and non-response codes.
- Missingness indicators: evaluate whether explicitly representing missingness improves model performance.

All imputation parameters must be learned from the training data only and then applied to validation and test data to prevent data leakage.

### 7. Scientific Considerations

The observed missingness may reflect survey eligibility, non-response, or other participation-related factors. The missing-data mechanism cannot be determined from missingness percentages alone.

Therefore, missing-value treatment will be selected only after further assessment and comparison of model performance.

### 8. Conclusion

The missing-value pattern analysis identified 886 participants with at least one missing predictor value. The findings provide a basis for selecting and evaluating appropriate missing-value treatment strategies before model training.