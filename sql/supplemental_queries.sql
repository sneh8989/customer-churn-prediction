-- supplemental_01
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
    COUNT(CASE WHEN Churn = 'Yes' THEN 1 END)
        AS churned_customers,
    ROUND(
        100.0 * AVG(
            CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END
        ),
        2
    ) AS churn_rate_pct
FROM charge_groups
GROUP BY charge_group
ORDER BY MIN(MonthlyCharges);


-- supplemental_02
SELECT
    TechSupport AS tech_support,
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
GROUP BY TechSupport
ORDER BY churn_rate_pct DESC, tech_support;


-- supplemental_03
SELECT
    PaperlessBilling AS paperless_billing,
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
GROUP BY PaperlessBilling
ORDER BY churn_rate_pct DESC, paperless_billing;