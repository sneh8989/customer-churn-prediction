-- query_01
SELECT
    COUNT(*) AS total_customers,
    COUNT(CASE WHEN Churn = 'Yes' THEN 1 END) AS churned_customers,
    COUNT(CASE WHEN Churn = 'No' THEN 1 END) AS retained_customers,
    ROUND(
        100.0 * AVG(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END),
        2
    ) AS churn_rate_pct,
    ROUND(AVG(MonthlyCharges), 2) AS avg_monthly_charges,
    ROUND(AVG(tenure), 2) AS avg_tenure_months
FROM customers;

-- query_02
SELECT
    Contract AS contract_type,
    COUNT(*) AS total_customers,
    COUNT(CASE WHEN Churn = 'Yes' THEN 1 END) AS churned_customers,
    ROUND(
        100.0 * AVG(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END),
        2
    ) AS churn_rate_pct
FROM customers
GROUP BY Contract
ORDER BY churn_rate_pct DESC, contract_type;

-- query_03
WITH tenure_groups AS (
    SELECT
        CASE
            WHEN tenure <= 12 THEN '0-12 months'
            WHEN tenure <= 24 THEN '13-24 months'
            WHEN tenure <= 48 THEN '25-48 months'
            ELSE '49+ months'
        END AS tenure_group,
        tenure,
        Churn
    FROM customers
)
SELECT
    tenure_group,
    COUNT(*) AS total_customers,
    COUNT(CASE WHEN Churn = 'Yes' THEN 1 END) AS churned_customers,
    ROUND(
        100.0 * AVG(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END),
        2
    ) AS churn_rate_pct
FROM tenure_groups
GROUP BY tenure_group
ORDER BY MIN(tenure);

-- query_04
SELECT
    InternetService AS internet_service,
    COUNT(*) AS total_customers,
    COUNT(CASE WHEN Churn = 'Yes' THEN 1 END) AS churned_customers,
    ROUND(
        100.0 * AVG(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END),
        2
    ) AS churn_rate_pct
FROM customers
GROUP BY InternetService
ORDER BY churn_rate_pct DESC, internet_service;

-- query_05
SELECT
    PaymentMethod AS payment_method,
    COUNT(*) AS total_customers,
    COUNT(CASE WHEN Churn = 'Yes' THEN 1 END) AS churned_customers,
    ROUND(
        100.0 * AVG(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END),
        2
    ) AS churn_rate_pct
FROM customers
GROUP BY PaymentMethod
ORDER BY churn_rate_pct DESC, payment_method;

-- query_06
WITH charge_groups AS (
    SELECT
        CASE
            WHEN MonthlyCharges < 35 THEN 'Under 35'
            WHEN MonthlyCharges < 65 THEN '35 to under 65'
            WHEN MonthlyCharges < 95 THEN '65 to under 95'
            ELSE '95+'
        END AS charge_group,
        MonthlyCharges,
        Churn
    FROM customers
)
SELECT
    charge_group,
    COUNT(*) AS total_customers,
    COUNT(CASE WHEN Churn = 'Yes' THEN 1 END) AS churned_customers,
    ROUND(
        100.0 * AVG(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END),
        2
    ) AS churn_rate_pct
FROM charge_groups
GROUP BY charge_group
ORDER BY MIN(MonthlyCharges);

-- query_07
SELECT
    TechSupport AS tech_support,
    COUNT(*) AS total_customers,
    COUNT(CASE WHEN Churn = 'Yes' THEN 1 END) AS churned_customers,
    ROUND(
        100.0 * AVG(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END),
        2
    ) AS churn_rate_pct
FROM customers
GROUP BY TechSupport
ORDER BY churn_rate_pct DESC, tech_support;

-- query_08
SELECT
    CASE
        WHEN SeniorCitizen = 1 THEN 'Senior Citizen'
        ELSE 'Non-Senior Citizen'
    END AS customer_group,
    COUNT(*) AS total_customers,
    COUNT(CASE WHEN Churn = 'Yes' THEN 1 END) AS churned_customers,
    ROUND(
        100.0 * AVG(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END),
        2
    ) AS churn_rate_pct
FROM customers
GROUP BY SeniorCitizen
ORDER BY churn_rate_pct DESC, customer_group;

-- query_09
SELECT
    PaperlessBilling AS paperless_billing,
    COUNT(*) AS total_customers,
    COUNT(CASE WHEN Churn = 'Yes' THEN 1 END) AS churned_customers,
    ROUND(
        100.0 * AVG(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END),
        2
    ) AS churn_rate_pct
FROM customers
GROUP BY PaperlessBilling
ORDER BY churn_rate_pct DESC, paperless_billing;

-- query_10
SELECT
    Churn AS churn_status,
    COUNT(*) AS total_customers,
    ROUND(SUM(MonthlyCharges), 2) AS total_monthly_charges,
    ROUND(AVG(MonthlyCharges), 2) AS avg_monthly_charges
FROM customers
GROUP BY Churn
ORDER BY Churn DESC;