# Sales & Business Performance Intelligence Dashboard

A portfolio-ready Streamlit dashboard with executive KPIs, interactive filters, business performance charts, a rotatable 3D sales/profit/quantity explorer, transaction search and CSV export.

## Project files
- `app.py` — main Streamlit dashboard
- `data/sales_business_data.csv` — 3,500-row synthetic demonstration dataset
- `requirements.txt` — Python dependencies

## Run on Windows (beginner-friendly)
1. Extract the ZIP file.
2. Open the extracted `sales_business_intelligence_project` folder.
3. Click the address bar in File Explorer, type `cmd`, and press Enter.
4. Run these commands one at a time:

```bat
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

If `py` does not work but `python` does, replace `py` with `python`.

5. Your browser should open the dashboard. If it does not, copy the `Local URL` shown in the terminal (usually http://localhost:8501) into Chrome or Edge.

## Dataset columns
Order ID, Order Date, Region, State, City, Category, Sub-Category, Product, Segment, Customer ID, Sales, Quantity, Discount, Profit, Payment Mode, Ship Mode.

## Important presentation note
The included dataset is **synthetic demonstration data**, not audited company data. Say this clearly during your review. The project demonstrates a realistic BI workflow and dashboard design; it should not be represented as actual company performance.

## Suggested 60-second project explanation
"This project is a Sales and Business Performance Intelligence Dashboard built with Python, Streamlit, Pandas and Plotly. It brings sales, profitability, regional performance, customer segments and product performance into one interactive view. Users can filter the reporting period, region, category and segment. The 3D explorer helps investigate the relationship between transaction revenue, profit and quantity. The dashboard also highlights loss-making orders and supports transaction-level search and export. The purpose is to convert raw sales transactions into actionable business insights."
