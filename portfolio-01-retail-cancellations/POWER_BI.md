# Re-create the audit in Power BI Desktop

1. Import `data/transactions.csv` and set invoice_no, stock_code, description and line_type to Text, quantity and unit_price_cents to Whole Number, invoice_date to Date.
2. In Power Query, add a custom column **category** with this M formula:

```powerquery
let
    flagged = Text.StartsWith(Text.Trim([invoice_no]), "C", Comparer.OrdinalIgnoreCase)
in
    if flagged and [line_type] <> "merchandise" then "non_merchandise"
    else if flagged and ([quantity] >= 0 or [unit_price_cents] <= 0) then "invalid_cancellation"
    else if flagged and [quantity] < 0 and [unit_price_cents] > 0 and [line_type] = "merchandise" then "included"
    else if [quantity] < 0 then "unflagged_negative"
    else "other"
```

3. Close & Apply; name the table Transactions. Add measures:

```dax
Included Lines = CALCULATE(COUNTROWS(Transactions), Transactions[category] = "included")
Cancelled Units = CALCULATE(-SUM(Transactions[quantity]), Transactions[category] = "included")
Recorded Cancellation Value = CALCULATE(SUMX(Transactions, -Transactions[quantity] * Transactions[unit_price_cents] / 100), Transactions[category] = "included")
Cancellation Invoice IDs = CALCULATE(DISTINCTCOUNT(Transactions[invoice_no]), Transactions[category] = "included")
```

Format monetary measure as GBP. Use separate sorted horizontal bar charts by stock code/description and the two measures. Add cards for invoice IDs, units and value; add a monthly table using a Year-Month field derived from invoice_date; add an unfiltered audit table (category and COUNTROWS). Compare all figures to outputs/results.json. No custom visuals required.

If adding non-synthetic UCI records, review non-product stock codes explicitly rather than guessing from their format and cite the dataset. Do not present this project as real-employer experience.
