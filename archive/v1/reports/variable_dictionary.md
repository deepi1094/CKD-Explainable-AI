# CKD Explainable AI – Variable Dictionary

## Dataset 01: Urine Albumin and Creatinine

**File:** `ALB_CR_L.xpt`  
**Source:** CDC NHANES 2021–2023  
**Category:** Laboratory Data

### 1. Dataset Overview

This dataset contains urine albumin and urine creatinine measurements. These measurements are used to calculate the Albumin-to-Creatinine Ratio (ACR), an important indicator for evaluating kidney-related laboratory patterns.

### 2. Variable Descriptions

**SEQN – Participant ID**
- Unique identification number for each participant.
- Used to connect information across NHANES datasets.

**URXUMA – Urine Albumin**
- Measures albumin concentration in urine.
- Unit: µg/mL.

**URXUMS – Urine Albumin (SI Unit)**
- Represents urine albumin in an alternative unit.
- Unit: mg/L.

**URDUMALC – Albumin Comment Code**
- 0: At or above the detection limit.
- 1: Below the detection limit.
- Helps interpret the albumin measurement.

**URXUCR – Urine Creatinine**
- Measures creatinine concentration in urine.
- Unit: mg/dL.

**URXCRS – Urine Creatinine (SI Unit)**
- Represents urine creatinine in an alternative unit.
- Unit: µmol/L.

**URDUCRLC – Creatinine Comment Code**
- 0: At or above the detection limit.
- 1: Below the detection limit.
- Helps interpret the creatinine measurement.

**URDACT – Albumin-to-Creatinine Ratio (ACR)**
- Represents the ratio of urine albumin to urine creatinine.
- Unit: mg/g.
- Calculated and provided by CDC.

### 3. Important Data Handling Notes

1. `SEQN` will be used to merge this dataset with other NHANES datasets.
2. Albumin and creatinine are available in two different units.
3. Comment codes must be preserved while processing laboratory measurements.
4. Missing values and below-detection-limit values must be handled according to CDC documentation.
5. Original raw data files will remain unchanged.

### 4. Research Consideration

Urine ACR is an important kidney-related laboratory indicator. However, a single ACR measurement cannot independently confirm chronic kidney disease because clinical CKD requires evidence of persistence over time.

### 5. Official Reference

CDC NHANES – Albumin & Creatinine (ALB_CR_L), 2021–2023.

### 6. CDC Codebook Verification

The following details were checked against the official CDC NHANES documentation:

1. `URXUMA` represents urine albumin concentration in µg/mL.
2. `URXUMS` represents urine albumin in mg/L.
3. `URXUCR` represents urine creatinine in mg/dL.
4. `URXCRS` represents urine creatinine in µmol/L.
5. `URDACT` is the CDC-provided Albumin-to-Creatinine Ratio (ACR), measured in mg/g.
6. CDC calculates ACR using urine albumin divided by urine creatinine, multiplied by 100.
7. Comment codes `URDUMALC` and `URDUCRLC` indicate whether measurements are below the detection limit.

**Research caution:** Below-detection-limit values and their imputed measurements must be handled according to CDC documentation. They must not automatically be treated as missing values.




---





## Dataset 02: Blood Biochemistry Profile

**File:** `BIOPRO_L.xpt`  
**Source:** CDC NHANES 2021–2023  
**Category:** Laboratory Data


### 1. Dataset Overview

This dataset contains blood biochemistry measurements collected from NHANES participants. It includes kidney-related markers, electrolytes, glucose, proteins and other biochemical measurements.

### 2. Important Variables

**SEQN – Participant ID**
- Unique identification number.
- Used to merge this dataset with other NHANES files.

**WTPH2YR – Phlebotomy Sample Weight**
- Weight assigned to account for participation in blood specimen collection.
- Important for appropriate analysis of blood laboratory measurements.

**LBXSCR – Serum Creatinine**
- Measures creatinine concentration in blood.
- Unit: mg/dL.
- Used when calculating estimated kidney function (eGFR).
- **Research note:** If creatinine is used to construct our target, it must not also be used as a model predictor.

**LBXSBU – Blood Urea Nitrogen (BUN)**
- Measures nitrogen in the blood in the form of urea.
- Unit: mg/dL.
- Relevant to kidney-related laboratory analysis.

**LBXSAL – Serum Albumin**
- Measures albumin concentration in blood.
- Unit: g/dL.
- Provides information about blood protein levels.

**LBXSC3SI – Bicarbonate**
- Measures bicarbonate concentration.
- Unit: mmol/L.
- Relevant to acid-base balance.

**LBXSCLSI – Chloride**
- Measures chloride concentration in blood.
- Unit: mmol/L.
- An important electrolyte measurement.

**LBXSKSI – Potassium**
- Measures potassium concentration in blood.
- Unit: mmol/L.
- Important for electrolyte balance.

**LBXSNASI – Sodium**
- Measures sodium concentration in blood.
- Unit: mmol/L.
- Important for fluid and electrolyte balance.

**LBXSPH – Phosphorus**
- Measures phosphorus concentration in blood.
- Unit: mg/dL.
- Relevant to mineral balance and kidney function.

**LBXSCA – Total Calcium**
- Measures total calcium concentration in blood.
- Unit: mg/dL.
- Relevant to mineral metabolism.

**LBXSUA – Uric Acid**
- Measures uric acid concentration in blood.
- Unit: mg/dL.
- Can be considered as an additional biochemical feature.

**LBXSGL – Serum Glucose**
- Measures glucose concentration in blood.
- Unit: mg/dL.
- Provides general metabolic information. It should not be used alone to determine diabetes status.

### 3. Important Data Handling Notes

1. `SEQN` will be used for dataset merging.
2. `WTPH2YR` must be considered when performing survey-based analysis of blood measurements.
3. Below-detection-limit results must be interpreted using CDC comment codes and documentation.
4. Missing values must be evaluated before selecting model features.
5. Original raw data files must remain unchanged.

### 4. Research Consideration

Serum creatinine and BUN are important kidney-related laboratory measurements. However, if serum creatinine is used to calculate the eGFR-based target, it must be excluded from the predictor features to avoid target leakage.

The final predictor list will be decided after target construction and data-quality checks.

### 5. Official Reference

CDC NHANES – Standard Biochemistry Profile (BIOPRO_L), 2021–2023.




### 6. CDC Codebook Verification

The following details were verified against the official CDC documentation:

1. The eligible sample for this dataset is examined participants aged 12 years and older.
2. `WTPH2YR` is the phlebotomy two-year sample weight.
3. A `WTPH2YR` value of 0 means that an eligible participant did not provide a blood sample. It does not mean an ordinary missing value.
4. CDC recommends using `WTPH2YR` when analyzing variables derived from blood analytes.
5. `LBXSCR` represents serum creatinine in mg/dL.
6. `LBXSBU` represents blood urea nitrogen (BUN) in mg/dL.
7. `LBXSAL` represents serum albumin in g/dL.
8. `LBXSC3SI` represents bicarbonate in mmol/L.
9. Glucose, cholesterol, and triglyceride measurements in this profile are not substitutes for their respective reference-method measurements.

**Research caution:** The appropriate sample weight must be selected for the combined analysis. Serum creatinine must not be used as a predictor if it is used to calculate the eGFR-based target.





---






## Dataset 03: Body Measurements

**File:** `BMX_L.xpt`  
**Source:** CDC NHANES 2021–2023  
**Category:** Physical Examination Data

### 1. Dataset Overview

This dataset contains physical measurements collected from NHANES participants during their examination.

It provides information about body weight, height, Body Mass Index (BMI), and waist circumference.

### 2. Important Variables

**SEQN – Participant ID**
- Unique identification number.
- Used to merge this dataset with other NHANES files.

**BMXWT – Body Weight**
- Measures the participant's body weight.
- Unit: kg.

**BMXHT – Standing Height**
- Measures the participant's standing height.
- Unit: cm.
- Available for participants aged 2 years and above.

**BMXBMI – Body Mass Index**
- Represents body mass relative to height.
- Unit: kg/m².
- Useful for studying body composition patterns.

**BMXWAIST – Waist Circumference**
- Measures waist circumference.
- Unit: cm.
- Useful for studying abdominal obesity and metabolic risk factors.

### 3. Important Data Handling Notes

1. `SEQN` will be used for dataset merging.
2. Some measurements are available only for specific age groups.
3. Missing measurements must be examined before model development.
4. Original raw data must remain unchanged.
5. BMI should not be treated as a direct diagnostic marker for CKD.

### 4. Research Consideration

Body measurements such as BMI and waist circumference can provide useful information about obesity-related risk factors. These variables may support the analysis of CKD-associated laboratory patterns but cannot independently establish CKD.

### 5. Official Reference

CDC NHANES – Body Measures (BMX_L), 2021–2023.

### 6. CDC Codebook Verification

The following details were verified against the official CDC documentation:

1. The dataset includes examined NHANES participants.
2. `BMXWT` represents body weight in kilograms and is collected across all ages.
3. `BMXHT` represents standing height in centimeters and is collected for participants aged 2 years and older.
4. `BMXBMI` represents Body Mass Index in kg/m².
5. CDC calculates BMI as weight in kilograms divided by height in meters squared, rounded to one decimal place.
6. `BMXWAIST` represents waist circumference in centimeters and is collected for participants aged 2 years and older.
7. Some measurements have age-specific eligibility requirements.
8. The examination sample weight should be considered when performing population-level analysis.

**Research caution:** Missing measurements may be related to age eligibility or examination circumstances. Extreme values must be investigated rather than automatically deleted. BMI is not a direct diagnostic test for CKD.





---





## Dataset 04: Blood Pressure and Cholesterol

**File:** `BPQ_L.xpt`  
**Source:** CDC NHANES 2021–2023  
**Category:** Health Questionnaire Data

### 1. Dataset Overview

This dataset contains questionnaire responses about high blood pressure, high cholesterol, and related medication use.

Participants aged 16 years and older were eligible.

### 2. Important Variables

**SEQN – Participant ID**
- Unique participant identification number.
- Used for dataset merging.

**BPQ020 – History of High Blood Pressure**
- Indicates whether a doctor or health professional has ever diagnosed the participant with hypertension.
- 1 = Yes; 2 = No.

**BPQ030 – Repeated High Blood Pressure Diagnosis**
- Indicates whether the participant was told on two or more different visits that they had high blood pressure.
- 1 = Yes; 2 = No.

**BPQ150 – Blood Pressure Medication**
- Indicates whether the participant currently takes prescribed medication for high blood pressure.
- 1 = Yes; 2 = No.

**BPQ080 – History of High Cholesterol**
- Indicates whether a doctor or health professional has ever told the participant that their blood cholesterol was high.
- 1 = Yes; 2 = No.

**BPQ101D – Cholesterol Medication**
- Indicates whether the participant currently takes prescribed medication to lower blood cholesterol.
- 1 = Yes; 2 = No.

### 3. Important Data Handling Notes

1. `SEQN` will be used for merging.
2. These questions were asked only of eligible participants aged 16 and above.
3. Refused and don't-know responses must not be treated as ordinary No responses.
4. Missing values may occur because of questionnaire skip patterns.
5. Original raw data must remain unchanged.

### 4. Research Consideration

High blood pressure and high cholesterol are relevant health factors for studying kidney-related laboratory patterns. However, questionnaire responses do not independently establish CKD.

### 5. Official Reference

CDC NHANES – Blood Pressure & Cholesterol (BPQ_L), 2021–2023.


### 6. CDC Codebook Verification

The following details were verified against the official CDC documentation:

1. Participants aged 16 years and older were eligible for this questionnaire.
2. `BPQ020` asks whether a doctor or health professional has ever diagnosed high blood pressure.
3. `BPQ030` asks whether high blood pressure was reported on two or more different visits.
4. `BPQ150` asks whether the participant currently takes prescribed medication for high blood pressure.
5. `BPQ080` asks whether a doctor or health professional has ever reported high blood cholesterol.
6. `BPQ101D` asks whether the participant currently takes prescribed medication to lower blood cholesterol.
7. Response codes include Yes (1), No (2), Refused (7), and Don't know (9), where applicable.
8. Several questions follow conditional skip patterns, so blank responses do not automatically mean No.
9. When BPQ data are combined with MEC examination data, the examination sample weight should be used.

**Research caution:** Preserve refused and don't-know responses separately during initial processing. Do not automatically convert them into No.






---






## Dataset 05: Demographic Variables and Sample Weights

**File:** `DEMO_L.xpt`  
**Source:** CDC NHANES 2021–2023  
**Category:** Demographic and Survey Design Data

### 1. Dataset Overview

This dataset provides demographic information about NHANES participants, including age, gender, race and ethnicity, examination weights, and survey design information.

It is an important dataset for combining participant information and conducting statistically appropriate analysis.

### 2. Important Variables

**SEQN – Participant ID**
- Unique identification number.
- Used to merge all selected NHANES datasets.

**RIDAGEYR – Age in Years**
- Represents participant age at screening.
- Participants aged 80 years and above are coded as 80.

**RIAGENDR – Gender**
- 1 = Male.
- 2 = Female.

**RIDRETH3 – Race and Hispanic Origin**
- Represents NHANES race and ethnicity categories.
- Includes Mexican American, other Hispanic, non-Hispanic White, non-Hispanic Black, non-Hispanic Asian, and other non-Hispanic races.

**WTINT2YR – Interview Sample Weight**
- Weight used for analyses based on interview data.

**WTMEC2YR – MEC Examination Sample Weight**
- Weight used for analyses involving Mobile Examination Center examination data.

**SDMVSTRA – Survey Strata**
- Identifies the survey sampling stratum.
- Used in complex survey analysis.

**SDMVPSU – Primary Sampling Unit**
- Identifies the primary sampling unit.
- Used along with survey strata for variance estimation.

### 3. Important Data Handling Notes

1. `SEQN` will be used as the common participant identifier.
2. Age values of 80 represent participants aged 80 years and older.
3. Interview and examination weights are not interchangeable.
4. The appropriate weight must be selected based on the components included in the analysis.
5. `SDMVSTRA` and `SDMVPSU` must be retained for survey-design analysis.
6. Missing survey weights must not be replaced with other weights.
7. Original raw data must remain unchanged.

### 4. Research Consideration

Demographic variables can help examine differences in CKD-associated laboratory patterns across participant groups.

NHANES uses a complex survey design. Therefore, appropriate sample weights, strata, and primary sampling units must be considered when producing population-level estimates.

### 5. Official Reference

CDC NHANES – Demographic Variables and Sample Weights (DEMO_L), 2021–2023.


### 6. CDC Codebook Verification

The following details were verified against the official CDC documentation:

1. All participants in the NHANES August 2021–August 2023 sample are included in this dataset.
2. `RIDAGEYR` represents age in years at screening. Participants aged 80 years and older are coded as 80.
3. `RIAGENDR` represents the participant's gender category in the NHANES dataset: 1 = Male and 2 = Female.
4. `RIDRETH3` contains six race and Hispanic-origin categories. The valid codes are 1, 2, 3, 4, 6, and 7.
5. `WTINT2YR` is the full-sample two-year interview weight.
6. `WTMEC2YR` is the full-sample two-year MEC examination weight. A value of 0 indicates that the participant was not examined in the MEC.
7. `SDMVSTRA` represents the masked variance pseudo-stratum.
8. `SDMVPSU` represents the masked variance pseudo-primary sampling unit.
9. NHANES analyses must use the appropriate sample weight depending on the data components included.

**Research caution:** Interview and examination weights are not interchangeable. The correct weight must be selected after deciding which datasets and measurements are included in the analysis.






---





## Dataset 06: Diabetes Questionnaire

**File:** `DIQ_L.xpt`  
**Source:** CDC NHANES 2021–2023  
**Category:** Health Questionnaire Data

### 1. Dataset Overview

This dataset contains information about diabetes, prediabetes, and the use of diabetes-related medication.

It provides useful information about metabolic health factors that may be associated with kidney-related laboratory patterns.

### 2. Important Variables

**SEQN – Participant ID**
- Unique identification number.
- Used for merging datasets.

**DIQ010 – Doctor-Diagnosed Diabetes**
- Indicates whether a doctor or health professional has ever told the participant that they have diabetes.
- 1 = Yes; 2 = No; 3 = Borderline.

**DIQ160 – Prediabetes History**
- Indicates whether a doctor or health professional has ever told the participant that they have prediabetes or elevated blood sugar that is not high enough to be classified as diabetes.
- 1 = Yes; 2 = No.

**DIQ180 – Blood Glucose Testing History**
- Indicates whether the participant had a blood test for high blood sugar or diabetes within the previous three years.
- 1 = Yes; 2 = No.

**DIQ050 – Current Insulin Use**
- Indicates whether the participant currently takes insulin.
- 1 = Yes; 2 = No.

**DIQ070 – Diabetes Medication**
- Indicates whether the participant currently takes diabetic pills to lower blood sugar.
- 1 = Yes; 2 = No.

### 3. Important Data Handling Notes

1. `SEQN` will be used for dataset merging.
2. Some questions are asked only of participants with a history of diabetes.
3. Missing values may occur because of questionnaire skip patterns.
4. Refused and don't-know responses must be handled separately.
5. Original raw data must remain unchanged.

### 4. Research Consideration

Diabetes is an important metabolic factor to consider when studying CKD-associated laboratory patterns.

Self-reported diabetes history can provide useful contextual information, but it should not be treated as a substitute for laboratory measurements.

### 5. Official Reference

CDC NHANES – Diabetes (DIQ_L), 2021–2023.


### 6. CDC Codebook Verification

The following details were verified against the official CDC documentation:

1. The dataset includes participants aged 1 year and older, but eligibility varies by question.
2. `DIQ010` asks whether a doctor or health professional has ever told the participant that they have diabetes.
3. `DIQ010` response codes include Yes (1), No (2), Borderline (3), Refused (7), and Don't know (9).
4. `DIQ160` asks whether the participant has ever been told they have prediabetes. Its target group is aged 12 years and older.
5. `DIQ180` asks whether the participant had a blood test for high blood sugar or diabetes within the previous three years. Its target group is aged 12 years and older.
6. `DIQ050` asks whether the participant is currently taking insulin.
7. `DIQ070` asks whether the participant takes diabetic pills to lower blood sugar.
8. Insulin-related questions are asked according to the participant's reported diabetes history.
9. Missing responses may result from questionnaire skip patterns.
10. When DIQ data are combined with MEC examination or full-sample laboratory data, the appropriate MEC examination weight should be used.

**Research caution:** Refused, don't-know, borderline, and missing responses must be handled separately. Questionnaire blanks must not automatically be treated as No.





---





## Dataset 07: Kidney Conditions – Urology

**File:** `KIQ_U_L.xpt`  
**Source:** CDC NHANES 2021–2023  
**Category:** Kidney Health Questionnaire Data

### 1. Dataset Overview

This dataset contains self-reported information about kidney conditions, dialysis, urinary incontinence, and nocturia.

It provides additional context about participants' reported kidney health and urinary symptoms.

### 2. Important Variables

**SEQN – Participant ID**
- Unique participant identification number.
- Used for dataset merging.

**KIQ022 – History of Weak or Failing Kidneys**
- Indicates whether a doctor or health professional has ever told the participant that they had weak or failing kidneys.
- 1 = Yes; 2 = No.

**KIQ025 – Dialysis in the Previous 12 Months**
- Indicates whether the participant received hemodialysis or peritoneal dialysis during the previous 12 months.
- 1 = Yes; 2 = No.

**KIQ005 – Frequency of Urinary Leakage**
- Indicates how often the participant experiences urinary leakage.
- Responses range from never to every day or night.

**KIQ010 – Amount of Urinary Leakage**
- Indicates the amount of urine lost during urinary leakage.

**KIQ042 – Urinary Leakage During Physical Activities**
- Provides information about urinary leakage associated with physical activities.

**KIQ044 – Urinary Leakage Before Reaching the Toilet**
- Provides information about urinary leakage associated with urgency.

**KIQ052 – Urinary Leakage Frequency**
- Provides additional information about urinary leakage patterns.

**KIQ481 – Nocturia**
- Indicates the number of times the participant usually gets up during the night to urinate.
- A value of 0 represents no nighttime urination.

### 3. Important Data Handling Notes

1. `SEQN` will be used for merging.
2. Participants aged 20 years and older were eligible for this questionnaire.
3. Some questions are collected through different interview procedures.
4. Zero values must be preserved when they represent valid responses.
5. Missing values must be distinguished from valid zero values.
6. Questionnaire skip patterns must be considered.
7. Original raw data must remain unchanged.

### 4. Research Consideration

Self-reported kidney history and dialysis information can be useful for exploratory analysis and comparison with laboratory-based indicators.

However, these questionnaire variables will not be used to construct the primary laboratory-based target. Their use as model predictors will also be evaluated carefully to avoid information leakage and bias.

### 5. Official Reference

CDC NHANES – Kidney Conditions - Urology (KIQ_U_L), 2021–2023.


### 6. CDC Codebook Verification

The following details were verified against the official CDC documentation:

1. Participants aged 20 years and older were eligible for this questionnaire.
2. `KIQ022` asks whether a doctor or health professional has ever told the participant that they had weak or failing kidneys.
3. `KIQ025` asks whether the participant received dialysis during the previous 12 months.
4. `KIQ005` asks how often the participant experiences urinary leakage.
5. `KIQ010` asks how much urine the participant loses each time.
6. `KIQ042` asks about urinary leakage during physical activities.
7. `KIQ044` asks about urinating before reaching the toilet.
8. `KIQ052` asks how much urinary leakage affects daily activities.
9. `KIQ481` asks how many times the participant usually wakes up during the night to urinate.
10. A value of 0 for `KIQ481` is a valid response indicating zero nighttime urination.
11. `KIQ022` and `KIQ025` are household interview variables, while the urinary symptom and nocturia questions are MEC interview variables.
12. The appropriate interview or examination sample weight must be selected according to the variables being analyzed.

**Research caution:** This dataset contains self-reported information. It must not be used by itself to establish a laboratory-based CKD target. Questionnaire responses and valid zero values must be preserved correctly.