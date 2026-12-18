-- query_01
SELECT
    COUNT(*) AS total_customers
FROM customers;


-- query_02
SELECT
    COUNT(CASE WHEN Churn = 'Yes' THEN 1 END)
        AS churned_customers,
    COUNT(CASE WHEN Churn = 'No' THEN 1 END)
        AS retained_customers
FROM customers;


-- query_03
SELECT
    COUNT(*) AS total_customers,
    SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END)
        AS churned_customers,
    ROUND(
        100.0 * SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END)
        / NULLIF(COUNT(*), 0),
        2
    ) AS churn_rate_pct
FROM customers;


-- query_04
SELECT
    Contract AS contract_type,
    COUNT(*) AS total_customers,
    SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END)
        AS churned_customers,
    ROUND(
        100.0 * SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END)
        / COUNT(*),
        2
    ) AS churn_rate_pct
FROM customers
GROUP BY Contract
ORDER BY churn_rate_pct DESC, contract_type;


-- query_05
SELECT
    Churn AS churn_status,
    COUNT(*) AS total_customers,
    ROUND(AVG(MonthlyCharges), 2)
        AS avg_monthly_charges,
    ROUND(SUM(MonthlyCharges), 2)
        AS total_monthly_charges
FROM customers
GROUP BY Churn
ORDER BY Churn DESC;


-- query_06
SELECT
    InternetService AS internet_service,
    COUNT(*) AS total_customers,
    COUNT(CASE WHEN Churn = 'Yes' THEN 1 END)
        AS churned_customers,
    ROUND(
        100.0 * AVG(
            CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END
        ),
        2
    ) AS churn_rate_pct
FROM customers
GROUP BY InternetService
ORDER BY churn_rate_pct DESC, internet_service;


-- query_07
SELECT
    PaymentMethod AS payment_method,
    COUNT(*) AS total_customers,
    COUNT(CASE WHEN Churn = 'Yes' THEN 1 END)
        AS churned_customers,
    ROUND(
        100.0 * AVG(
            CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END
        ),
        2
    ) AS churn_rate_pct
FROM customers
GROUP BY PaymentMethod
ORDER BY churn_rate_pct DESC, payment_method;


-- query_08
SELECT
    CASE
        WHEN SeniorCitizen = 1 THEN 'Senior Citizen'
        ELSE 'Non-Senior Citizen'
    END AS customer_group,
    COUNT(*) AS total_customers,
    COUNT(CASE WHEN Churn = 'Yes' THEN 1 END)
        AS churned_customers,
    ROUND(
        100.0 * AVG(
            CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END
        ),
        2
    ) AS churn_rate_pct
FROM customers
GROUP BY SeniorCitizen
ORDER BY churn_rate_pct DESC, customer_group;


-- query_09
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
    COUNT(CASE WHEN Churn = 'Yes' THEN 1 END)
        AS churned_customers,
    ROUND(
        100.0 * AVG(
            CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END
        ),
        2
    ) AS churn_rate_pct
FROM tenure_groups
GROUP BY tenure_group
ORDER BY MIN(tenure);


-- query_10
SELECT
    customerID,
    Contract,
    MonthlyCharges,
    Churn
FROM customers
WHERE Churn = 'Yes'
ORDER BY MonthlyCharges DESC, customerID ASC
LIMIT 10;