CREATE TABLE IF NOT EXISTS customers (
    customerID TEXT PRIMARY KEY NOT NULL,

    gender TEXT NOT NULL
        CHECK (gender IN ('Male', 'Female')),

    SeniorCitizen INTEGER NOT NULL
        CHECK (SeniorCitizen IN (0, 1)),

    Partner TEXT NOT NULL
        CHECK (Partner IN ('Yes', 'No')),

    Dependents TEXT NOT NULL
        CHECK (Dependents IN ('Yes', 'No')),

    tenure INTEGER NOT NULL
        CHECK (tenure >= 0),

    PhoneService TEXT NOT NULL
        CHECK (PhoneService IN ('Yes', 'No')),

    MultipleLines TEXT NOT NULL
        CHECK (
            MultipleLines IN (
                'Yes', 'No', 'No phone service'
            )
        ),

    InternetService TEXT NOT NULL
        CHECK (
            InternetService IN (
                'DSL', 'Fiber optic', 'No'
            )
        ),

    OnlineSecurity TEXT NOT NULL
        CHECK (
            OnlineSecurity IN (
                'Yes', 'No', 'No internet service'
            )
        ),

    OnlineBackup TEXT NOT NULL
        CHECK (
            OnlineBackup IN (
                'Yes', 'No', 'No internet service'
            )
        ),

    DeviceProtection TEXT NOT NULL
        CHECK (
            DeviceProtection IN (
                'Yes', 'No', 'No internet service'
            )
        ),

    TechSupport TEXT NOT NULL
        CHECK (
            TechSupport IN (
                'Yes', 'No', 'No internet service'
            )
        ),

    StreamingTV TEXT NOT NULL
        CHECK (
            StreamingTV IN (
                'Yes', 'No', 'No internet service'
            )
        ),

    StreamingMovies TEXT NOT NULL
        CHECK (
            StreamingMovies IN (
                'Yes', 'No', 'No internet service'
            )
        ),

    Contract TEXT NOT NULL
        CHECK (
            Contract IN (
                'Month-to-month',
                'One year',
                'Two year'
            )
        ),

    PaperlessBilling TEXT NOT NULL
        CHECK (PaperlessBilling IN ('Yes', 'No')),

    PaymentMethod TEXT NOT NULL
        CHECK (
            PaymentMethod IN (
                'Electronic check',
                'Mailed check',
                'Bank transfer (automatic)',
                'Credit card (automatic)'
            )
        ),

    MonthlyCharges REAL NOT NULL
        CHECK (MonthlyCharges >= 0),

    TotalCharges REAL
        CHECK (
            TotalCharges IS NULL OR TotalCharges >= 0
        ),

    Churn TEXT NOT NULL
        CHECK (Churn IN ('Yes', 'No')),

    CHECK (length(trim(customerID)) > 0),
    CHECK (TotalCharges IS NOT NULL OR tenure = 0)
) STRICT;

CREATE INDEX IF NOT EXISTS idx_customers_churn
ON customers (Churn);

CREATE INDEX IF NOT EXISTS idx_customers_contract
ON customers (Contract);

CREATE INDEX IF NOT EXISTS idx_customers_tenure
ON customers (tenure);