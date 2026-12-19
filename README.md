# Interactive Store Sales Dashboard – India

An end-to-end data analytics and business intelligence project analyzing Indian retail grocery store sales (`2015–2018`, Tamil Nadu, India) featuring:

1. **Interactive Web Dashboard (`app.py`)** built with **Streamlit + Plotly** (4 KPI cards, 4 interactive charts, working Date & Region filters, Navy Blue & Teal light design, CSV export).
2. **Python Data Pipeline & EDA** (`scripts/data_cleaning.py` + `notebooks/sales_analysis.ipynb`).
3. **Power BI Desktop Assets** (`dashboard/DAX_Measures_and_Setup_Guide.md` + `dashboard/navy_teal_theme.json`) for building `Indian_Store_Sales_Dashboard.pbix`.

![Interactive Streamlit Dashboard](screenshots/streamlit_dashboard.png)

---

## Project Structure

```text
Interactive-Sales-Dashboard/
├── .streamlit/
│   └── config.toml                            # Light theme with Navy Blue & Teal styling
├── data/
│   ├── raw/
│   │   └── store_sales_india.csv              # Original unmodified dataset (9,994 rows)
│   └── processed/
│       └── cleaned_store_sales.csv            # Cleaned & enriched dataset
├── scripts/
│   └── data_cleaning.py                       # Pandas cleaning, validation & date formatting script
├── notebooks/
│   └── sales_analysis.ipynb                   # Executed EDA, KPIs, 4 charts & filter tests
├── dashboard/
│   ├── DAX_Measures_and_Setup_Guide.md        # Complete DAX formulas & Power BI step-by-step guide
│   └── navy_teal_theme.json                   # Power BI Navy Blue & Teal visual theme
├── reports/
│   └── sales_insights.md                      # Executive business insights & recommendations
├── screenshots/
│   ├── streamlit_dashboard.png                # Live Streamlit + Plotly dashboard screenshot
│   └── dashboard_preview.png                  # Notebook-generated 16:9 summary preview
├── app.py                                     # Interactive Streamlit + Plotly dashboard
├── requirements.txt                           # Python dependencies
└── README.md                                  # Project documentation
```

---

## Dataset Source

- **Dataset:** *Supermart Grocery Sales - Retail Analytics Dataset* (Tamil Nadu, India retail store orders)
- **Raw File:** `data/raw/store_sales_india.csv` (`9,994` orders, `11` columns, `2015-01-03` to `2018-12-30`)
- **Downloaded From:** Public GitHub mirror (`WMF07/GroceryDataAnalysis`) of the open Kaggle retail analytics dataset.
- **Database Required:** None — uses local CSV files directly.

---

## Key Metrics (Verified Actual Results)

- **Total Sales:** `₹14,956,982.00`
- **Total Profit:** `₹3,747,121.20` (`25.05%` overall margin)
- **Total Orders:** `9,994`
- **Sales Growth % (Latest YoY, 2018 vs 2017):** `+28.55%`
- **Top Category (Sales):** `Eggs, Meat & Fish` (`₹2,267,401.00`)
- **Top Category (Profit):** `Snacks` (`₹568,178.85`)
- **Top Region:** `West` (`₹4,798,743.00`, `32.08%` of total sales)

---

## How to Run the Dashboard & Pipeline

1. **Install dependencies:**
   ```powershell
   py -m pip install -r requirements.txt
   ```

2. **Run the data cleaning script (optional — already executed):**
   ```powershell
   py scripts/data_cleaning.py
   ```

3. **Launch the interactive Streamlit + Plotly dashboard:**
   ```powershell
   py -m streamlit run app.py
   ```
   Open the local URL printed in the terminal (typically `http://localhost:8501`) to interact with the **Order Date Range** and **Region** filters, hover over charts, and export filtered CSV data.

4. **Explore or re-run the Jupyter Notebook:**
   ```powershell
   py -m jupyter notebook notebooks/sales_analysis.ipynb
   ```

---

## Optional: Completing the Power BI Desktop `.pbix` Report

Power BI Desktop `.pbix` files use a proprietary binary format and cannot be generated headlessly without manual GUI interaction (no fake `.pbix` file was created). To save a `.pbix` copy in Power BI Desktop, follow [`dashboard/DAX_Measures_and_Setup_Guide.md`](dashboard/DAX_Measures_and_Setup_Guide.md) using [`data/processed/cleaned_store_sales.csv`](data/processed/cleaned_store_sales.csv) and [`dashboard/navy_teal_theme.json`](dashboard/navy_teal_theme.json).


## Complete Project Files

The complete project files are available on Google Drive.

[Click here to access the complete project files](https://drive.google.com/drive/folders/1GP6UZspuxv99LyQGwVHxL17vjt-v0Qru?usp=sharing)

