# Business Requirements Document

## 1. Project Overview

**Project Name:** Customer Churn Prediction

**Domain:** Telecommunications

**Project Phase:** AIML-006 — Data Engineering and Business Analysis

## 2. Business Problem

Telecommunication companies face customer churn when existing customers discontinue their services. Customer churn can reduce recurring revenue and increase customer acquisition costs.

The organization requires a reliable data analysis system to understand historical churn patterns, identify customer segments with elevated churn rates and support future customer retention strategies.

## 3. Business Objectives

- Measure the overall customer churn rate.
- Identify customer segments with higher churn rates.
- Analyze relationships between customer tenure, contracts, services, billing and churn.
- Estimate monthly charges associated with churned customers.
- Generate evidence-based business insights.
- Prepare a reliable dataset for future machine learning development.

## 4. Stakeholders

| Stakeholder | Responsibility |
|---|---|
| Business Management | Review business performance |
| Customer Retention Team | Identify retention opportunities |
| Marketing Team | Understand customer segments |
| Data Analyst | Generate and interpret SQL insights |
| Machine Learning Engineer | Prepare reliable data for future predictive models |

## 5. Key Performance Indicators

| KPI | Definition |
|---|---|
| Total Customers | Number of valid customer records |
| Churned Customers | Number of customers with Churn = Yes |
| Retained Customers | Number of customers with Churn = No |
| Churn Rate | Churned customers divided by total customers, multiplied by 100 |
| Average Monthly Charges | Mean monthly charges |
| Average Customer Tenure | Mean customer tenure in months |
| Churn-Associated Monthly Charges | Sum of monthly charges for churned customers |

## 6. Business Questions

1. What is the overall customer churn rate?
2. Which contract type has the highest churn rate?
3. How does customer tenure relate to churn?
4. Which internet service type has the highest churn rate?
5. How does payment method relate to churn?
6. How do monthly charge ranges relate to churn?
7. How does technical support availability relate to churn?
8. How does churn differ between senior and non-senior customers?
9. How does paperless billing relate to churn?
10. What monthly charges are associated with churned customers?

## 7. Functional Requirements

- Load the customer dataset from a CSV file.
- Validate the expected 21 dataset columns.
- Detect missing values, duplicate customer IDs, invalid values and incorrect data types.
- Preserve the original raw dataset without modification.
- Import valid customer records into SQLite.
- Prevent duplicate records during repeated ingestion.
- Execute ten SQL business queries.
- Export query results into individual CSV files.
- Generate a structured data quality report.
- Document at least five evidence-based business observations.

## 8. Non-Functional Requirements

- Reproducibility through documented setup instructions.
- Modular and maintainable Python code.
- Reliable error handling.
- Automated testing of critical functionality.
- Version control using Git and GitHub.
- Consistent and interpretable query outputs.

## 9. Project Scope

### In Scope

- Business requirement analysis
- Dataset acquisition
- Data dictionary
- Data quality validation
- SQLite integration
- SQL business analysis
- Automated testing
- Project documentation

### Out of Scope

- Machine learning model training
- Model hyperparameter optimization
- Prediction API deployment
- Frontend development
- Real-time churn prediction

## 10. Assumptions and Limitations

- The dataset contains historical customer observations.
- Customer IDs are expected to be unique.
- Churn rates must use valid customer records as their denominator.
- Statistical associations do not establish causation.
- Churn-associated monthly charges are not a verified measurement of actual revenue loss.
- Missing or invalid values must be reported and handled using documented validation rules.

## 11. Success Criteria

The project will be considered successful when valid source records are reproducibly imported into SQLite without duplicates, all ten business queries execute successfully, at least five evidence-based insights are documented and all required automated tests pass.