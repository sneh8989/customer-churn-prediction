# Data Dictionary

## Overview

IBM Telco Customer Churn contains 7,043 customer observations and 21 columns. The CSV is loaded into a Pandas string DataFrame. SQLite customers_raw stores the original accepted fields as TEXT, including whitespace-only TotalCharges; the schema permits an actual null for TotalCharges only under the documented zero-tenure rule.

## Column Definitions and Types

| Column | Logical type | Raw SQLite staging type | Expected values or description |
|---|---|---|---|
| customerID | Identifier | TEXT | Unique non-empty customer identifier |
| gender | Categorical | TEXT | Male, Female |
| SeniorCitizen | Binary integer | TEXT | 0, 1 |
| Partner | Categorical | TEXT | Yes, No |
| Dependents | Categorical | TEXT | Yes, No |
| tenure | Integer | TEXT | Non-negative months with the provider |
| PhoneService | Categorical | TEXT | Yes, No |
| MultipleLines | Categorical | TEXT | Yes, No, No phone service |
| InternetService | Categorical | TEXT | DSL, Fiber optic, No |
| OnlineSecurity | Categorical | TEXT | Yes, No, No internet service |
| OnlineBackup | Categorical | TEXT | Yes, No, No internet service |
| DeviceProtection | Categorical | TEXT | Yes, No, No internet service |
| TechSupport | Categorical | TEXT | Yes, No, No internet service |
| StreamingTV | Categorical | TEXT | Yes, No, No internet service |
| StreamingMovies | Categorical | TEXT | Yes, No, No internet service |
| Contract | Categorical | TEXT | Month-to-month, One year, Two year |
| PaperlessBilling | Categorical | TEXT | Yes, No |
| PaymentMethod | Categorical | TEXT | Electronic check, Mailed check, Bank transfer (automatic), Credit card (automatic) |
| MonthlyCharges | Decimal | TEXT | Finite non-negative monthly charge amount |
| TotalCharges | Decimal-like raw text | TEXT (nullable) | Finite non-negative accumulated charge amount or missing under the zero-tenure rule |
| Churn | Binary categorical target | TEXT | Yes = churned; No = retained |

## Analytical View

The customers view reads customers_raw. SeniorCitizen and tenure are cast to INTEGER; MonthlyCharges is cast to REAL; categorical values and customer identifiers are trimmed for consistent grouping. TotalCharges is returned unchanged as raw text (or actual null, if supplied). These query-time expressions do not rewrite staged values.

## Data Quality Definitions

- Null value: actual missing value, e.g. pandas NA, distinct from an empty string.
- Blank value: empty or whitespace-only string.
- Duplicate row: a repeated complete record.
- Duplicate customer ID: a repeated customer identifier, checked separately from duplicate rows.
- Record acceptance rate: accepted records divided by total records, multiplied by 100. It is not a claim that all cells are populated.

## Validation and Data Preservation

Required fields must be present and non-empty. Customer IDs must be unique among accepted records. Numeric values must be finite and non-negative; SeniorCitizen must be 0 or 1. Categorical values must be within their documented domains. A missing TotalCharges is allowed only for zero tenure.

Original source text is preserved in raw staging. No permanent imputation, deletion of otherwise valid rows or numerical conversion of TotalCharges is performed during AIML-006. Permanent cleaning is scheduled for AIML-007.
