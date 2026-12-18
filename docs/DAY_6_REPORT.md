# AIML-006 — Day 6 Report (Corrective Revision)

- **Project:** Customer Churn Prediction
- **Date:** 18 December 2026
- **Author:** Sneh Kheni

## 1. Revision Scope

The original pipeline passed its execution tests and was merged in pull request #1 (41313ab). The subsequent technical review identified requirement-adherence gaps: standard-library ingestion and testing rather than Pandas and Pytest, premature normalization before SQLite staging, no separate CLI modes, a missing assigned top-ten query, incomplete data quality statistics, absent misclassification cost discussion and pending independent exercises.

The corrective branch fix/aiml-006-requirement-compliance addresses these identified issues while preserving the working project. The verification results below are from the intern's local terminal logs on that corrective branch. Final mentor assessment and viva are separate from successful technical execution.

## 2. Corrected Data Engineering Architecture

The verified source CSV passes structural checks and is loaded into a Pandas string DataFrame. Validation reports actual nulls, blanks, duplicate rows and duplicate customer IDs separately. Accepted original rows are imported transactionally into customers_raw. The customers view performs numeric conversion for SQL analysis without altering the original TotalCharges field.

## 3. Verified Data Quality Results

| Metric | Result |
|---|---:|
| Expected and loaded columns | 21 |
| Total source records | 7,043 |
| Accepted records | 7,043 |
| Rejected records | 0 |
| Record acceptance rate | 100.0% |
| Blank values (all TotalCharges) | 11 |
| Actual null values | 0 |
| Duplicate rows | 0 |
| Duplicate customer IDs | 0 |
| Raw SQLite records | 7,043 |
| Unique SQLite customer IDs | 7,043 |
| Blank raw SQLite TotalCharges | 11 |
| Actual raw SQLite NULL TotalCharges | 0 |
| Exact original accepted values preserved | True |
| SQLite integrity | ok |
| Raw CSV modified | False |

The allowed blank TotalCharges values belong to zero-tenure customers. They are preserved as text, not converted to SQL NULL or imputed. The 100% acceptance rate describes accepted records, not complete population of every cell.

## 4. Assigned SQL Results

| Query | Requirement | Result |
|---|---|---|
| 01 | Total customers | 7,043 |
| 02 | Churned and retained counts | 1,869 and 5,174 |
| 03 | Overall churn percentage | 26.54% |
| 04 | Contract type | 3 groups |
| 05 | Charges by churn status | 2 groups |
| 06 | Internet service | 3 groups |
| 07 | Payment method | 4 groups |
| 08 | Senior citizen status | 2 groups |
| 09 | Tenure segmentation | 4 groups |
| 10 | Top ten churned customers by monthly charges | 10 records, highest 118.35 |

All ten assigned CSVs and three supplemental CSVs passed read-only reconciliation against their SQL query results. Supplemental reports cover monthly charge bands, technical support and paperless billing.

## 5. Evidence-Based Business Insights

### Insight 1 — Contract type

Month-to-month customers recorded a churn rate of 42.71%, compared with 11.27% for one-year contracts and 2.83% for two-year contracts. Evaluate retention incentives and possible subscription options for month-to-month customers.

### Insight 2 — Tenure

Customers with 0–12 months of tenure had a churn rate of 47.44%, compared with 9.51% for 49+ months. Investigate customer onboarding and early engagement.

### Insight 3 — Internet service

Fiber optic customers had a churn rate of 41.89%, compared with 18.96% for DSL and 7.40% for no internet service. Investigate satisfaction, pricing, service reliability and customer mix.

### Insight 4 — Payment method

Electronic check customers recorded 45.29% churn, compared with 15.24% for automatic credit card payments. Evaluate billing experiences and possible payment-related friction.

### Insight 5 — Technical support

The supplemental technical support query showed a 41.64% churn rate among customers without support, compared with 15.17% among customers with support. Evaluate the availability and usefulness of technical support.

These observations are descriptive associations, not established causal explanations. Suggested interventions require additional evaluation.

## 6. Monthly Charges and Business Misclassification Costs

The 1,869 churned customers had combined historical monthly charges of 139,130.85 and average monthly charges of 74.44. Retained customers had average monthly charges of 61.27. These charges are not independently established revenue losses.

A future false-negative churn prediction could miss a retention opportunity. A false-positive prediction could waste retention incentives and staff time on a customer who would stay. No specific monetary misclassification costs are established. Future model evaluation should consider precision, recall, F1 and business-informed threshold selection rather than accuracy alone.

## 7. Automated Testing and Verification

| Verification | Local execution result |
|---|---|
| Pytest | 53 passed, 6 subtests passed in 2.34 seconds |
| Existing regression tests | 30 passed |
| Native Pytest compliance cases | 23 passed |
| Dependency check | No broken requirements found |
| Python compilation | Passed |
| Full pipeline | Passed |
| Separate CLI execution modes | Passed |
| SQLite integrity | Passed |
| Exact source-to-raw-table comparison | Passed |
| Ten assigned SQL output comparisons | Passed |
| Three supplemental output comparisons | Passed |
| Read-only verification | Passed |
| Hash and timestamp comparison before/after verification | No artifact changes observed |

Tests cover synthetic fixtures, actual data integration, parameterized validation, raw staging, repeatable ingestion, failed transaction rollback, CLI dispatch, invalid flag combinations, artifact tamper detection, missing database handling and top-ten query ordering.

## 8. Corrections and Verification Evidence

| Review issue | Revision status |
|---|---|
| Pandas ingestion | Implemented and verified |
| Separate CLI modes | Implemented and verified |
| Raw staging preservation | Implemented and exact comparison passed |
| Missing top-ten SQL requirement | Implemented, 10 exported records |
| Blank/null/duplicate-row statistics | Implemented, verified |
| Pytest framework | Implemented with 23 native cases plus 30 existing regression tests |
| Misclassification costs | Documented without invented financial amounts |
| Misleading data quality score | Replaced by record acceptance rate in production report |
| Independent coding exercises | Implementations supplied and outputs verified; independent authorship subject to mentor confirmation |

## 9. Git History of Corrective Branch

| Commit | Change |
|---|---|
| f40daa0 | Pandas ingestion, independent practice and raw-preserving validation |
| 9dd10b5 | Raw SQLite staging and analytical view |
| 6363434 | Separate CLI modes and read-only verification |
| af80915 | Align assigned SQL and preserve supplemental analysis |
| e3c08fa | Pytest-native requirement compliance and artifact verification tests |

Repository: https://github.com/sneh8989/customer-churn-prediction

## 10. Final Status

All identified technical corrections have been implemented and tested locally on the corrective branch. The independent Python function and three SQL exercises were supplied by the intern, and their implementations and outputs were reviewed. Independent authorship, viva marks, corrective pull request review and final assignment approval remain subject to the mentor's assessment. AIML-007 will cover permanent cleaning and exploratory analysis.
