# Explainable AI for Chronic Kidney Disease (CKD) Classification

## Categorical Variable Special Code Verification

### 1. Objective

The objective of this analysis is to inspect the categorical predictor variables and identify special response codes that require appropriate treatment before model training.

### 2. Variables Examined

Five categorical variables were examined:

- RIDRETH1
- DIQ010
- BPQ020
- BPQ080
- BPQ101D

### 3. Observed Value Distribution

| Variable | Observed Values |
|---|---|
| RIDRETH1 | 1, 2, 3, 4, 5 |
| DIQ010 | 1, 2, 3, 9 |
| BPQ020 | 1, 2, 9 |
| BPQ080 | 1, 2, 9 |
| BPQ101D | 1, 2, 9 |

### 4. Special Code Interpretation

| Code | Interpretation | Proposed Treatment |
|---|---|---|
| 1 | Yes (where applicable) | Retain |
| 2 | No (where applicable) | Retain |
| 3 | Borderline diabetes (DIQ010) | Retain |
| 7 | Refused | Treat as missing if present |
| 9 | Don't know | Treat as missing |

The interpretation of codes is variable-specific and must follow the corresponding NHANES codebook.

### 5. Special Code Counts

| Variable | Code 9 Count |
|---|---:|
| DIQ010 | 1 |
| BPQ020 | 3 |
| BPQ080 | 32 |
| BPQ101D | 23 |

### 6. Important Observations

1. RIDRETH1 contains no observed special non-response codes.
2. DIQ010 contains one observation with code 9.
3. BPQ020 contains three observations with code 9.
4. BPQ080 contains 32 observations with code 9.
5. BPQ101D contains 23 observations with code 9.
6. DIQ010 code 3 represents borderline diabetes and must not be treated as a missing value.

### 7. Proposed Data Cleaning Strategy

- Preserve valid categorical responses.
- Convert confirmed Refused and Don't Know codes into missing values.
- Preserve the original dataset.
- Apply recoding only to a separate modeling-data copy.
- Perform imputation later using training data only.

### 8. Conclusion

The categorical variable inspection identified special response codes in four of the five selected variables. Appropriate treatment of these codes is necessary to prevent non-response values from being interpreted as meaningful categories during model training.