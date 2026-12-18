# Business Requirements Document

## 1. Project Overview

- **Project:** Customer Churn Prediction
- **Domain:** Telecommunications
- **Phase:** AIML-006 — Data Engineering and Business Analysis

## 2. Business Problem

Telecommunications providers face customer departures that may reduce recurring revenue and increase the cost of acquiring or retaining customers. This project provides a reliable source dataset and descriptive business analysis to support investigation of customer segments with elevated observed churn rates.

## 3. Business Objectives

- Measure historical customer churn and identify segments for further investigation.
- Analyze contract, tenure, service, demographic and billing relationships with churn.
- Summarize historical monthly charges associated with churned customers.
- Establish a reproducible raw staging layer for future data cleaning and modelling.
- Document five or more evidence-based business insights without claiming causation.

## 4. Stakeholders

| Stakeholder | Responsibility |
|---|---|
| Management | Review churn performance and strategy |
| Customer retention team | Investigate retention opportunities |
| Marketing team | Understand customer segments |
| Data analyst | Produce reproducible SQL reports |
| Machine learning engineer | Validate data and prepare the future modelling workflow |

## 5. Key Performance Indicators

| KPI | Definition |
|---|---|
| Total customers | Number of accepted customer records |
| Churned customers | Records with Churn = Yes |
| Retained customers | Records with Churn = No |
| Overall churn rate | Churned customers divided by accepted customers, multiplied by 100 |
| Segment churn rate | Churned customers in a segment divided by all accepted customers in that segment, multiplied by 100 |
| Average monthly charges | Mean monthly charges |
| Average tenure | Mean tenure in months |
| Churn-associated monthly charges | Historical sum of monthly charges for churned records; not confirmed revenue loss |

## 6. Assigned Business Questions

1. What is the total customer count?
2. How many customers churned and stayed?
3. What is the overall churn percentage?
4. How does churn rate vary by contract type?
5. How do average monthly charges vary by churn status?
6. How does churn rate vary by internet service?
7. How does churn rate vary by payment method?
8. How does churn rate vary by senior citizen status?
9. How does churn rate vary by tenure segment?
10. Which ten churned customers have the highest monthly charges?

Supplemental analyses examine monthly charge bands, technical support and paperless billing.

## 7. Functional Requirements

- Download and verify the original 21-column IBM source CSV using its recorded SHA-256 digest.
- Perform strict CSV structure checks and ingest a Pandas DataFrame while preserving raw string values.
- Independently count actual nulls, blank or whitespace-only values, duplicate rows and duplicate customer IDs.
- Validate required fields, categorical domains, finite non-negative numeric values and customer identifier uniqueness.
- Preserve the original raw CSV without modifications.
- Store accepted original records in a SQLite raw staging table, including original TotalCharges text. Defer permanent cleaning to Day 7.
- Provide an analytical view for query-time conversion of fields needed by SQL analysis.
- Perform parameterized, transactional, repeatable ingestion without duplicate customers.
- Implement independent --ingest, --analyze and read-only --verify modes.
- Export all ten assigned SQL reports and clearly label supplemental analyses.
- Generate a JSON quality report including record acceptance rate and separate quality issue statistics.
- Demonstrate native Pytest coverage and reproducible execution.

## 8. Non-Functional Requirements

Modularity, maintainability, reproducibility, integrity verification, error handling, transaction rollback, database connection cleanup, read-only analysis and verification, automated tests and version control.

## 9. Future Classification and Business Misclassification Costs

In a future churn classifier, the positive class is Churn = Yes. Accuracy alone is not an adequate business measure.

| Outcome | Meaning | Potential business consequence |
|---|---|---|
| True positive | Churning customer correctly flagged | Opportunity to assess and offer retention support |
| False negative | Churning customer predicted to stay | Missed retention opportunity and potential future revenue loss |
| False positive | Staying customer predicted to churn | Unnecessary outreach, incentives, time and possible customer friction |
| True negative | Staying customer correctly identified | Retention resources can be allocated elsewhere |

Missing truly at-risk customers can be costly, but indiscriminately flagging everyone also wastes resources. Future models should evaluate churn recall, precision, F1, confusion matrix and an operating threshold informed by retention capacity and validated cost estimates. No arbitrary currency amounts or financial loss assumptions are established at this phase.

## 10. Scope

In scope: business requirements, source and dictionary, raw data engineering, SQLite staging, SQL descriptive analysis, automated verification, documentation and version control.

Out of scope: permanent cleaning and exploratory data analysis (AIML-007); feature engineering, model training, threshold selection, prediction API, frontend and deployment (future work).

## 11. Limitations and Assumptions

The historical sample represents a fictional telecommunications company. Customer IDs are expected to be unique. Churn associations do not establish causation. Historical charges associated with departed customers are not verified revenue loss. The tenure and monthly charge bands are analytical groupings chosen by the project.

## 12. Acceptance Criteria

Verify the original source, document all 21 fields, report separate quality metrics, import every accepted raw record without duplicates, preserve raw values including blank TotalCharges, produce all ten assigned SQL reports, document at least five evidence-based insights, test CLI and database functionality, preserve existing artifacts on verification, provide reproducible setup and independently demonstrate the requested Python function and three SQL queries. Final independent-learning and assignment approval are determined by the mentor.
