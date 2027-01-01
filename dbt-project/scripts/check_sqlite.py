import csv, re, sqlite3, datetime, sys, os
root = sys.argv[1]
con = sqlite3.connect(":memory:")
con.create_function("year", 1, lambda d: datetime.date.fromisoformat(str(d)[:10]).year)
con.create_function("month", 1, lambda d: datetime.date.fromisoformat(str(d)[:10]).month)

def load_seed(name):
    rows = list(csv.DictReader(open(os.path.join(root, "seeds", name + ".csv"))))
    cols = list(rows[0].keys())
    con.execute(f"drop table if exists {name}")
    con.execute(f"create table {name} ({', '.join(cols)})")
    con.executemany(f"insert into {name} values ({','.join('?'*len(cols))})",
                    [tuple(r[c] for c in cols) for r in rows])

def render(sql):
    # SQLite CAST(x AS DATE/TIMESTAMP) returns a number (NUMERIC affinity), unlike Databricks.
    # The harness drops these casts so ISO date text stays text; the dbt models keep the real casts.
    sql = re.sub(r"cast\((\S+) as (date|timestamp)\)", r"\1", sql, flags=re.I)
    return re.sub(r"\{\{\s*ref\('([^']+)'\)\s*\}\}", r"\1", sql)

def run_model(path, name):
    sql = render(open(path).read())
    con.execute(f"drop view if exists {name}"); con.execute(f"drop table if exists {name}")
    con.execute(f"create table {name} as {sql}")

load_seed("raw_customers"); load_seed("raw_orders")
run_model(os.path.join(root, "models/staging/stg_customers.sql"), "stg_customers")
run_model(os.path.join(root, "models/staging/stg_orders.sql"), "stg_orders")
run_model(os.path.join(root, "models/marts/fct_orders.sql"), "fct_orders")
run_model(os.path.join(root, "models/marts/dim_customers.sql"), "dim_customers")
run_model(os.path.join(root, "models/marts/mart_monthly_revenue.sql"), "mart_monthly_revenue")

def q(s): return con.execute(s).fetchall()
fails = []
def check(label, got, want):
    print(("PASS " if got == want else "FAIL ") + label, got if got != want else "")
    if got != want: fails.append(label)

# generic tests from schema.yml
check("stg_orders order_id unique", q("select count(*)-count(distinct order_id) from stg_orders")[0][0], 0)
check("stg_orders order_id not null", q("select count(*) from stg_orders where order_id is null")[0][0], 0)
check("stg_orders status accepted", q("select count(*) from stg_orders where order_status not in ('completed','cancelled','returned')")[0][0], 0)
check("stg_customers unique", q("select count(*)-count(distinct customer_id) from stg_customers")[0][0], 0)
check("fct_orders customer relationship", q("select count(*) from fct_orders where customer_id not in (select customer_id from dim_customers)")[0][0], 0)
check("fct_orders order_id unique", q("select count(*)-count(distinct order_id) from fct_orders")[0][0], 0)
check("singular: no negative amounts", q("select count(*) from fct_orders where amount_usd < 0")[0][0], 0)
# business logic
check("dedupe keeps 10 orders", q("select count(*) from stg_orders")[0][0], 10)
check("status normalised (O1010 completed)", q("select order_status from stg_orders where order_id='O1010'"), [("completed",)])
check("recognised revenue total", round(q("select sum(recognised_revenue_usd) from fct_orders")[0][0], 2),
      round(120+80.5+200+310.75+99.99+150+42+75.25, 2))
check("monthly rows sum to orders", q("select sum(order_count) from mart_monthly_revenue")[0][0], 10)
check("monthly revenue = fct total", round(q("select sum(recognised_revenue_usd) from mart_monthly_revenue")[0][0], 2),
      round(q("select sum(recognised_revenue_usd) from fct_orders")[0][0], 2))
print("\nmonthly:", q("select * from mart_monthly_revenue order by 1,2"))
print("FAILURES:", fails or "none")
