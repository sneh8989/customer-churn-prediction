# Dataset Source and Integrity

## Source Information

- Dataset: IBM Telco Customer Churn
- Publisher: IBM
- Download date: 18 December 2026
- File format: CSV
- Local path: data/raw/telco_customer_churn.csv
- Expected records: 7,043
- Expected columns: 21
- Expected byte length: 970,457
- Target label: Churn

Repository:
https://github.com/IBM/telco-customer-churn-on-icp4d

Direct download:
https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv

## Integrity Reference

Expected SHA-256:

```text
16320c9c1ec72448db59aa0a26a0b95401046bef5d02fd3aeb906448e3055e91
```

The recorded downloaded file matched the checksum. The pipeline verifies it before ingestion and during read-only verification.

## Dataset Description

The sample includes demographics, subscription services, billing/account information and churn status for customers of a fictional telecommunications provider. It is used here for education and descriptive analysis.

## Raw Data Preservation

The original CSV is never overwritten or redistributed through Git. All columns are read as Pandas strings with automatic null conversion disabled, after explicit CSV structural checks. The accepted original field values are stored in the customers_raw SQLite table. Eleven whitespace-only TotalCharges values remain text and zero actual nulls were observed. The customers analytical view performs only query-time conversion of fields required by analysis.

## Limitations

The historical sample is not a live transaction stream. Observed associations do not establish causation, and the original data does not supply verified future revenue losses or retention intervention costs.
