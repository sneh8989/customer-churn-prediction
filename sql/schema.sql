-- Raw customer staging table.
-- All source values are stored as text.

CREATE TABLE IF NOT EXISTS customers_raw (
    customerID TEXT PRIMARY KEY NOT NULL,

    gender TEXT NOT NULL
        CHECK (trim(gender) IN ('Male', 'Female')),

    SeniorCitizen TEXT NOT NULL
        CHECK (trim(SeniorCitizen) IN ('0', '1')),

    Partner TEXT NOT NULL
        CHECK (trim(Partner) IN ('Yes', 'No')),

    Dependents TEXT NOT NULL
        CHECK (trim(Dependents) IN ('Yes', 'No')),

    tenure TEXT NOT NULL,

    PhoneService TEXT NOT NULL
        CHECK (trim(PhoneService) IN ('Yes', 'No')),

    MultipleLines TEXT NOT NULL
        CHECK (
            trim(MultipleLines) IN (
                'Yes', 'No', 'No phone service'
            )
        ),

    InternetService TEXT NOT NULL
        CHECK (
            trim(InternetService) IN (
                'DSL', 'Fiber optic', 'No'
            )
        ),

    OnlineSecurity TEXT NOT NULL
        CHECK (
            trim(OnlineSecurity) IN (
                'Yes', 'No', 'No internet service'
            )
        ),

    OnlineBackup TEXT NOT NULL
        CHECK (
            trim(OnlineBackup) IN (
                'Yes', 'No', 'No internet service'
            )
        ),

    DeviceProtection TEXT NOT NULL
        CHECK (
            trim(DeviceProtection) IN (
                'Yes', 'No', 'No internet service'
            )
        ),

    TechSupport TEXT NOT NULL
        CHECK (
            trim(TechSupport) IN (
                'Yes', 'No', 'No internet service'
            )
        ),

    StreamingTV TEXT NOT NULL
        CHECK (
            trim(StreamingTV) IN (
                'Yes', 'No', 'No internet service'
            )
        ),

    StreamingMovies TEXT NOT NULL
        CHECK (
            trim(StreamingMovies) IN (
                'Yes', 'No', 'No internet service'
            )
        ),

    Contract TEXT NOT NULL
        CHECK (
            trim(Contract) IN (
                'Month-to-month',
                'One year',
                'Two year'
            )
        ),

    PaperlessBilling TEXT NOT NULL
        CHECK (trim(PaperlessBilling) IN ('Yes', 'No')),

    PaymentMethod TEXT NOT NULL
        CHECK (
            trim(PaymentMethod) IN (
                'Electronic check',
                'Mailed check',
                'Bank transfer (automatic)',
                'Credit card (automatic)'
            )
        ),

    MonthlyCharges TEXT NOT NULL,

    TotalCharges TEXT,

    Churn TEXT NOT NULL
        CHECK (trim(Churn) IN ('Yes', 'No')),

    CHECK (length(trim(customerID)) > 0),

    CHECK (
        (
            TotalCharges IS NOT NULL
            AND trim(TotalCharges) <> ''
        )
        OR CAST(trim(tenure) AS INTEGER) = 0
    )
) STRICT;


-- Prevent duplicate normalized customer identifiers.

CREATE UNIQUE INDEX IF NOT EXISTS idx_raw_customer_id
ON customers_raw (trim(customerID));


-- Analysis indexes.

CREATE INDEX IF NOT EXISTS idx_raw_churn
ON customers_raw (trim(Churn));

CREATE INDEX IF NOT EXISTS idx_raw_contract
ON customers_raw (trim(Contract));


-- Analytical view.
-- Numeric conversion happens only during querying.

CREATE VIEW IF NOT EXISTS customers AS

SELECT
    trim(customerID) AS customerID,
    trim(gender) AS gender,
    CAST(SeniorCitizen AS INTEGER) AS SeniorCitizen,
    trim(Partner) AS Partner,
    trim(Dependents) AS Dependents,
    CAST(tenure AS INTEGER) AS tenure,
    trim(PhoneService) AS PhoneService,
    trim(MultipleLines) AS MultipleLines,
    trim(InternetService) AS InternetService,
    trim(OnlineSecurity) AS OnlineSecurity,
    trim(OnlineBackup) AS OnlineBackup,
    trim(DeviceProtection) AS DeviceProtection,
    trim(TechSupport) AS TechSupport,
    trim(StreamingTV) AS StreamingTV,
    trim(StreamingMovies) AS StreamingMovies,
    trim(Contract) AS Contract,
    trim(PaperlessBilling) AS PaperlessBilling,
    trim(PaymentMethod) AS PaymentMethod,
    CAST(MonthlyCharges AS REAL) AS MonthlyCharges,
    TotalCharges,
    trim(Churn) AS Churn

FROM customers_raw;