# Data Dictionary

## Overview

The dataset contains 21 columns representing customer demographics, subscription services, account information, billing details and churn status.

## Column Definitions

| Column | Logical Data Type | Description | Expected Values |
|---|---|---|---|
| customerID | String | Unique customer identifier | Unique non-empty ID |
| gender | Categorical | Customer gender recorded in the dataset | Male, Female |
| SeniorCitizen | Integer | Senior citizen indicator | 0, 1 |
| Partner | Categorical | Whether the customer has a partner | Yes, No |
| Dependents | Categorical | Whether the customer has dependents | Yes, No |
| tenure | Integer | Length of customer relationship in months | Non-negative integer |
| PhoneService | Categorical | Phone service subscription | Yes, No |
| MultipleLines | Categorical | Multiple telephone lines | Yes, No, No phone service |
| InternetService | Categorical | Internet service subscription type | DSL, Fiber optic, No |
| OnlineSecurity | Categorical | Online security service | Yes, No, No internet service |
| OnlineBackup | Categorical | Online backup service | Yes, No, No internet service |
| DeviceProtection | Categorical | Device protection service | Yes, No, No internet service |
| TechSupport | Categorical | Technical support service | Yes, No, No internet service |
| StreamingTV | Categorical | Television streaming service | Yes, No, No internet service |
| StreamingMovies | Categorical | Movie streaming service | Yes, No, No internet service |
| Contract | Categorical | Customer contract duration | Month-to-month, One year, Two year |
| PaperlessBilling | Categorical | Paperless billing indicator | Yes, No |
| PaymentMethod | Categorical | Customer payment mechanism | Electronic check, Mailed check, Bank transfer (automatic), Credit card (automatic) |
| MonthlyCharges | Float | Customer's monthly service charges | Non-negative decimal |
| TotalCharges | Float | Total accumulated customer charges | Non-negative decimal or missing |
| Churn | Categorical | Whether the customer churned | Yes, No |

## Column Classification

- Identifier: customerID
- Demographic attributes: 4
- Subscription service attributes: 9
- Account and billing attributes: 6
- Target variable: Churn

## Data Validation Rules

1. Customer IDs must be non-empty and unique.
2. All expected columns must be present.
3. Numeric values must be convertible to their expected types.
4. Tenure and charges must not be negative.
5. Categorical values must belong to their expected domains.
6. Missing values must be identified and reported.
7. The target variable must contain only Yes or No.

## Target Variable

Churn represents the historical customer departure status.

- Yes: Churned customer
- No: Non-churned customer

## Data Handling

All cleaning and type conversions must be performed without overwriting the original raw dataset.