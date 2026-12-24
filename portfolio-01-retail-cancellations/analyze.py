"""Reproduce the synthetic retail cancellation audit using Python's standard library."""
import csv, sqlite3, random, pathlib, json
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parent
DATA = ROOT / "data" / "transactions.csv"
SQL = ROOT / "sql" / "cancellations.sql"
OUT = ROOT / "outputs"
PRODUCTS = {
    "A100":("Steel bottle", 18.00), "A200":("Canvas tote",8.00),
    "A300":("Desk lamp",49.00), "A400":("Notebook pack",12.00),
    "A500":("Travel mug",24.00), "A600":("Storage box",32.00),
}
def generate():
    rng = random.Random(20261224)
    rows=[]
    for i in range(1, 241):
        month = 1+(i-1)//80
        sku = rng.choices(list(PRODUCTS), weights=[4,6,2,6,3,2])[0]
        desc, price = PRODUCTS[sku]
        qty=rng.randint(1,8)
        day=rng.randint(1,28)
        date=f"2026-{month:02d}-{day:02d}"
        rows.append((f"S{i:04}",sku,desc,qty,round(price*100),date,"merchandise"))
        p={"A100":0.14,"A200":0.30,"A300":0.36,"A400":0.10,"A500":0.15,"A600":0.12}[sku]
        if rng.random()<p:
            rows.append((f"C{i:04}",sku,desc,-rng.randint(1,qty),round(price*100),date,"merchandise"))
    # Deliberate anomalies for reconciliation; no claim these are actual transactions.
    rows.extend([
        ("C9001","POST","Postage",-1,600,"2026-03-12","service"),
        ("C9002","A100","Steel bottle",2,1800,"2026-03-12","merchandise"),
        ("S9003","A200","Canvas tote",-1,800,"2026-03-12","merchandise"),
        ("C9004","A400","Notebook pack",-2,0,"2026-03-12","merchandise"),
        ("c9005","A600","Storage box",-1,3200,"2026-03-12","merchandise"),
    ])
    DATA.parent.mkdir(exist_ok=True)
    with DATA.open("w",newline="") as f:
        w=csv.writer(f)
        w.writerow(("invoice_no","stock_code","description","quantity","unit_price_cents","invoice_date","line_type"))
        w.writerows(rows)
    return rows

def run():
    rows=generate()
    con=sqlite3.connect(":memory:")
    con.row_factory=sqlite3.Row
    con.execute("CREATE TABLE transactions(invoice_no TEXT NOT NULL, stock_code TEXT NOT NULL, description TEXT NOT NULL, quantity INTEGER NOT NULL, unit_price_cents INTEGER NOT NULL, invoice_date TEXT NOT NULL, line_type TEXT NOT NULL)")
    con.executemany("INSERT INTO transactions VALUES (?,?,?,?,?,?,?)",rows)
    con.executescript(SQL.read_text())
    ranking=[dict(r) for r in con.execute("SELECT * FROM product_summary ORDER BY cancelled_units DESC, stock_code")]
    audit=[dict(r) for r in con.execute("SELECT * FROM audit_summary ORDER BY category")]
    monthly=[dict(r) for r in con.execute("SELECT * FROM monthly_summary ORDER BY month")]
    total=dict(con.execute("SELECT COUNT(*) included_lines,COUNT(DISTINCT upper(trim(invoice_no))) distinct_cancelled_invoices, COALESCE(SUM(-quantity),0) cancelled_units,COALESCE(SUM(-quantity*unit_price_cents),0) recorded_value_cents FROM classified WHERE category='included'").fetchone())
    assert sum(x["lines"] for x in audit)==len(rows)
    assert sum(x["cancelled_units"] for x in ranking)==total["cancelled_units"]
    assert sum(x["recorded_value_cents"] for x in monthly)==total["recorded_value_cents"]
    assert con.execute("SELECT category FROM classified WHERE invoice_no='C9002'").fetchone()[0]=="invalid_cancellation"
    assert con.execute("SELECT category FROM classified WHERE invoice_no='c9005'").fetchone()[0]=="included"
    assert con.execute("SELECT category FROM classified WHERE invoice_no='C9001'").fetchone()[0]=="non_merchandise"
    assert con.execute("SELECT category FROM classified WHERE invoice_no='S9003'").fetchone()[0]=="unflagged_negative"
    assert con.execute("SELECT category FROM classified WHERE invoice_no='C9004'").fetchone()[0]=="invalid_cancellation"
    assert total["included_lines"] == total["distinct_cancelled_invoices"] # synthetic sample: one line per invoice
    OUT.mkdir(exist_ok=True)
    for filename,records in [("product_summary.csv",ranking),("audit_summary.csv",audit),("monthly_summary.csv",monthly)]:
        with (OUT/filename).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=records[0].keys())
            w.writeheader(); w.writerows(records)
    payload={"totals":total,"products":ranking,"audit":audit,"monthly":monthly}
    (OUT/"results.json").write_text(json.dumps(payload,indent=2)+"\n")
    render(payload)
    print(json.dumps(payload["totals"],indent=2)); print("All 9 reconciliation and edge-case checks passed.")

def render(result):
    import html
    totals=result["totals"]
    products=result["products"]
    money=lambda cents:f"£{cents/100:,.2f}"
    esc=lambda s:html.escape(str(s))
    def bars(items,key,formatter):
        maximum=max(i[key] for i in items)
        return "".join(f'<div class="barrow"><div>{esc(i["description"])}</div><div class="track"><div class="fill" style="width:{100*i[key]/maximum:.2f}%"></div></div><strong>{formatter(i[key])}</strong></div>' for i in sorted(items,key=lambda x:(-x[key],x["stock_code"])))
    leader=max(products,key=lambda x:x["cancelled_units"])
    valueleader=max(products,key=lambda x:x["recorded_value_cents"])
    audit="".join(f'<tr><td>{esc(x["category"].replace("_"," "))}</td><td>{x["lines"]}</td></tr>' for x in result["audit"])
    months="".join(f'<tr><td>{x["month"]}</td><td>{x["cancelled_units"]}</td><td>{money(x["recorded_value_cents"])}</td></tr>' for x in result["monthly"])
    page=f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Retail cancellation audit</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#edf2f5;color:#132d3b;font:16px system-ui}}main{{max-width:1100px;margin:auto;padding:26px}}header{{background:#102d40;color:white;padding:28px;border-radius:16px}}h1{{font-size:clamp(25px,4vw,40px);margin:8px 0}}.tag{{color:#9ce2ce;letter-spacing:.09em;font-size:12px}}.cards,.grid{{display:grid;gap:14px;margin:18px 0;grid-template-columns:repeat(auto-fit,minmax(240px,1fr))}}section,.kpi{{background:white;border:1px solid #d7e3eb;padding:20px;border-radius:16px}}.kpi b{{display:block;font-size:32px;margin-top:8px}}h2{{font-size:20px;margin:0 0 16px}}.barrow{{display:grid;grid-template-columns:minmax(90px,1fr) 1fr auto;gap:10px;align-items:center;margin:14px 0;font-size:13px}}.track{{background:#e7eef1;border-radius:5px;height:13px}}.fill{{background:#138d83;height:100%;border-radius:5px}}table{{width:100%;border-collapse:collapse}}th,td{{text-align:left;padding:10px;border-bottom:1px solid #e4ebef}}.note{{font-size:14px;line-height:1.6}}footer{{margin:20px 0;color:#4c6270;font-size:13px}}
</style><main><header><div class="tag">OPERATIONS ANALYTICS / CASE STUDY 01</div><h1>Retail cancellation audit</h1><div>Synthetic transaction sample · January–March 2026 · GBP</div></header>
<div class="cards"><div class="kpi">Included invoice IDs<b>{totals["distinct_cancelled_invoices"]}</b></div><div class="kpi">Cancelled units<b>{totals["cancelled_units"]:,}</b></div><div class="kpi">Recorded cancellation value<b>{money(totals["recorded_value_cents"])}</b></div></div>
<div class="grid"><section><h2>Which products lead by volume?</h2>{bars(products,"cancelled_units",lambda x:str(x))}</section><section><h2>Which lead by recorded value?</h2>{bars(products,"recorded_value_cents",money)}</section></div>
<div class="grid"><section><h2>By month</h2><table><thead><tr><th>Month</th><th>Units</th><th>Value</th></tr></thead>{months}</table></section><section><h2>Data quality reconciliation</h2><table><thead><tr><th>Category</th><th>Lines</th></tr></thead>{audit}</table></section></div>
<section class="note"><h2>Decision memo</h2><p><b>Investigate {esc(leader["description"])} for operational volume and {esc(valueleader["description"])} for recorded value exposure.</b> Review cancellation reason codes and fulfillment timelines before taking corrective action.</p><p>These data are synthetic and do not record reasons, actual refunds, or reliably matched original sale lines. Value is quantity × listed price, not lost profit. No order cancellation probability is inferred.</p></section>
<footer>Reproducible from the included CSV and SQLite script. AI-assisted portfolio demonstration; no employer or client data.</footer></main></html>"""
    (ROOT/"dashboard.html").write_text(page)
if __name__=="__main__": run()
