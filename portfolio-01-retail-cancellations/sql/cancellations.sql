-- Keep every row in the audit and classify mutually exclusive categories.
CREATE VIEW classified AS
SELECT *, CASE
 WHEN upper(substr(trim(invoice_no),1,1))='C' AND line_type<>'merchandise' THEN 'non_merchandise'
 WHEN upper(substr(trim(invoice_no),1,1))='C' AND (quantity>=0 OR unit_price_cents<=0) THEN 'invalid_cancellation'
 WHEN upper(substr(trim(invoice_no),1,1))='C' AND quantity<0 AND unit_price_cents>0 AND line_type='merchandise' THEN 'included'
 WHEN quantity<0 THEN 'unflagged_negative'
 ELSE 'other'
END AS category
FROM transactions;

CREATE VIEW product_summary AS
SELECT stock_code, MIN(description) AS description, COUNT(*) AS lines,
       SUM(-quantity) AS cancelled_units,
       SUM(-quantity*unit_price_cents) AS recorded_value_cents
FROM classified WHERE category='included'
GROUP BY stock_code;

CREATE VIEW monthly_summary AS
SELECT substr(invoice_date,1,7) AS month,
       COUNT(*) AS lines, SUM(-quantity) AS cancelled_units,
       SUM(-quantity*unit_price_cents) AS recorded_value_cents
FROM classified WHERE category='included'
GROUP BY substr(invoice_date,1,7);

CREATE VIEW audit_summary AS
SELECT category, COUNT(*) AS lines FROM classified GROUP BY category;
