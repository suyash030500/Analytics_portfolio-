# Retail cancellation audit — Portfolio Project 01

**Business question:** Which merchandise products should a retail operations team investigate first for cancellations, and does the priority change if it measures listed-price value instead of units?

This is an AI-assisted demonstration project using **synthetic**, seeded transactions, not actual company data or professional experience. The data schema and cancellation convention are inspired by the public [UCI Online Retail dataset](https://archive.ics.uci.edu/dataset/352/online%2Bretail) (Chen, 2015, DOI 10.24432/C5BW33); no UCI data rows are included.

## Reproduce
- Python 3.10+; no third-party dependencies
- Run `python analyze.py` from the project root.
- Open `dashboard.html` in a browser.
- Inspect `sql/cancellations.sql` for SQLite transformations and `outputs/` for supporting tables.

## Method
1. Keep invoice IDs and stock codes as text; retain all lines.
2. A valid merchandise cancellation is C-prefixed (case-insensitive), negative quantity, positive listed price and merchandise line type.
3. Count invoice IDs separately from line counts; sum absolute cancelled units and integer-cent recorded line value.
4. Produce separate product rankings by units and value, monthly totals and an audit of excluded rows.
5. Reconcile totals and explicitly test the deliberately inserted anomalies.

## Decision and caveats
Use the dashboard to prioritize high-volume products for processing review and higher recorded-value products for financial reconciliation. This does not establish root cause, realized refund value, cancellation probability or profit loss. The data is synthetic, with deliberate patterns, and does not represent a real company's performance.

## Power BI extension
See [POWER_BI.md](POWER_BI.md) for reproducing the visuals using the CSV and DAX. The supplied dashboard is standalone HTML; a native PBIX is not included.

## Interview discussion
- Explain how you would reconcile cancellations with original invoices without a reliable matching key.
- Why might a high-unit, low-price product and a low-unit, high-price product need different responses?
- What new fields would you collect to identify a likely root cause?

## Reproduced findings
- 49 included invoice IDs; 139 cancelled merchandise units; £2,843.00 recorded value.
- Volume leader: Canvas tote (41 units). Value leader: Desk lamp (£833.00).
- All nine reconciliation and edge-case checks pass on the supplied sample.

## Interactive notebook

[View the executed companion notebook on Kaggle](https://www.kaggle.com/code/suyash54/retail-cancellation-audit-operations-analytics).
