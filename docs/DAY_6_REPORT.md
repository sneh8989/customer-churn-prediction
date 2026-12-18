# AIML-006 — Day 6 Report

## Project: Customer Churn Prediction

## 1. Data Quality Results

| Metric | Result |
|---|---:|
| Total records | 7,043 |
| Total columns | 21 |
| Valid records | 7,043 |
| Rejected records | 0 |
| Duplicate customer IDs | 0 |
| Missing TotalCharges values | 11 |
| SQLite imported records | 7,043 |
| SQL queries executed | 10 |

All missing TotalCharges values were preserved as SQL NULL because the associated customers had zero tenure.

## 2. Business Performance Summary

- Total customers: 7,043
- Churned customers: 1,869
- Retained customers: 5,174
- Overall churn rate: 26.54%
- Average monthly charges: 64.76
- Average customer tenure: 32.37 months

## 3. Evidence-Based Business Insights

### Insight 1: Month-to-month customers have elevated churn rates

Month-to-month customers recorded a churn rate of 42.71%, compared with 11.27% for one-year contracts and 2.83% for two-year contracts.

Business recommendation: Evaluate retention incentives and longer-term subscription options.

### Insight 2: Customer churn is highest during the first year

Customers with tenure between zero and twelve months had a churn rate of 47.44%, compared with 9.51% among customers with tenure of at least 49 months.

Business recommendation: Improve onboarding and evaluate early-stage customer engagement initiatives.

### Insight 3: Fiber optic customers show higher churn rates

Fiber optic customers recorded a churn rate of 41.89%, compared with 18.96% for DSL customers and 7.40% for customers without internet service.

Business recommendation: Investigate fiber optic customer satisfaction, pricing and service reliability.

### Insight 4: Electronic check users have elevated churn rates

Customers paying through electronic checks recorded a churn rate of 45.29%, compared with 15.24% for automatic credit card payments.

Business recommendation: Investigate payment-related friction and evaluate incentives for convenient payment methods.

### Insight 5: Customers without technical support show elevated churn rates

Customers without technical support recorded a churn rate of 41.64%, compared with 15.17% for customers with technical support.

Business recommendation: Investigate whether improved technical support access and service engagement can improve customer retention.

## 4. Monthly Charges Analysis

The 1,869 churned customers had combined monthly charges of 139,130.85 and average monthly charges of 74.44.

Retained customers had average monthly charges of 61.27.

The combined monthly charges of churned customers represent historical charges associated with churned records, not confirmed revenue loss.

## 5. Limitations

All findings are descriptive statistical associations derived from the dataset. They do not establish causation. Proposed retention interventions require additional investigation and evaluation.

## 6. Technical Outcome

The implemented pipeline preserves the raw dataset, validates customer records, performs repeatable SQLite ingestion and exports ten reproducible SQL business analysis reports.

## 7. Automated Testing Results

| Verification | Result |
|---|---|
| Automated tests | 30/30 passed |
| Test execution time | 1.586 seconds |
| Failed tests | 0 |
| Python dependency check | Passed |
| Python compilation | Passed |
| Database integrity | Passed |
| Repeatable ingestion | Passed |
| Source dataset integrity | Passed |
| End-to-end pipeline | Passed |

The project successfully executed from a fresh SQLite
database and reproduced all ten SQL business reports
without modifying the original dataset.