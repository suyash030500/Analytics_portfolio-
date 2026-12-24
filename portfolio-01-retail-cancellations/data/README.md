# Synthetic transaction data

Generated with a fixed random seed by `analyze.py`; no private or employer data. One row represents an invoice line, not necessarily an order. Deliberately anomalous lines test the exclusions.

| Column | Definition |
|---|---|
| invoice_no | Text identifier; C/c prefix denotes a cancellation flag |
| stock_code | Text identifier for product or service |
| description | Human-readable product/service name |
| quantity | Signed number of units on the line |
| unit_price_cents | Listed unit price in GBP pence; integer for exact arithmetic |
| invoice_date | ISO date (YYYY-MM-DD) of recorded line |
| line_type | Merchandise or service |

The sample does not establish actual refunds or cancellation cause. For details about each exclusion see `sql/cancellations.sql`.
