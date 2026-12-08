# 🔧 HANDY — Smart Data Warehouse
### *Because your data deserves a helping hand*

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9%2B-4A1020?style=for-the-badge&logo=python&logoColor=F0E8D8"/>
  <img src="https://img.shields.io/badge/Streamlit-1.x-8B1A3A?style=for-the-badge&logo=streamlit&logoColor=F0E8D8"/>
  <img src="https://img.shields.io/badge/scikit--learn-ML-D4BFA0?style=for-the-badge&logo=scikit-learn&logoColor=4A1020"/>
  <img src="https://img.shields.io/badge/SQLite-Warehouse-8B1A3A?style=for-the-badge&logo=sqlite&logoColor=F0E8D8"/>
  <img src="https://img.shields.io/badge/Live%20App-handyy.streamlit.app-8B1A3A?style=for-the-badge&logo=streamlit&logoColor=F0E8D8"/>
</p>

<p align="center">
  <a href="https://handyy.streamlit.app/" target="_blank">
    <strong>🚀 Try HANDY Live → handyy.streamlit.app</strong>
  </a>
</p>

HANDY is a Minecraft-pixel-themed, end-to-end data warehouse application built with Streamlit. Upload any CSV, let HANDY clean and warehouse your data, then explore it through interactive OLAP dashboards, train ML models, and generate detailed profiling reports — zero configuration required.

---

## 📸 Features

| Tab | What it does | Research Topic |
|-----|-------------|----------------|
| ⚙️ ETL Pipeline | Auto-clean, type-detect, null-fill, date-parse, load to SQLite | AI-Driven ETL Processes |
| 📊 Analytics Dashboard | OLAP filters, KPI cards, bar/pie/trend/heatmap charts | Predictive Analytics in DW |
| 🤖 ML Predictions | Random Forest regressor + Gradient Boosting classifier + live predictor | ML-Based Query Optimization |
| 🔬 Data Profiling | Statistical summary, distribution explorer, outlier detection (IQR) | Deep Learning for DW Design |

---

## 🌐 Live Demo

**→ https://handyy.streamlit.app/**

Try it with one of the included datasets:

| Dataset | Rows | Domain | ML R² | Accuracy |
|---------|------|--------|-------|----------|
| `ecommerce_orders.csv` | 2,000 | Retail / E-Commerce | 0.982 | 97.5% |
| `restaurant_orders.csv` | 2,500 | Food & Delivery | 0.767 | 84.8% |
| `hospital_data.csv` | 1,800 | Healthcare | 0.327 | 68.3% |
| `hr_employee.csv` | 1,500 | Human Resources | 0.906 | 58.7% |

---

## 🚀 Run Locally

### 1. Clone the repo
```bash
git clone https://github.com/Muhammad-Usman55/HANDY.git
cd HANDY
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the app
```bash
streamlit run app.py
```

Then open **http://localhost:8501** in your browser.

---

## 📂 Project Structure

```
handy/
├── app.py                  # Main Streamlit application
├── requirements.txt        # Python dependencies
├── .gitignore              # Files to ignore (DB, cache, etc.)
├── README.md               # You are here
├── .streamlit/
│   └── config.toml         # HANDY colour theme
├── ecommerce_orders.csv    # Test dataset — E-Commerce (2,000 rows)
├── hospital_data.csv       # Test dataset — Healthcare (1,800 rows)
├── hr_employee.csv         # Test dataset — HR & Payroll (1,500 rows)
└── restaurant_orders.csv   # Test dataset — Food Delivery (2,500 rows)
```

---

## 🔧 How to Use

1. **Landing Page** — Click **Get Started** to enter the warehouse.
2. **ETL Pipeline tab** — Upload any CSV and click **Run ETL Pipeline**. HANDY auto-cleans the data, parses messy columns (currency symbols, rating strings, etc.), and loads everything into a SQLite warehouse.
3. **Analytics Dashboard** — Use filters, explore KPIs and charts. Column mapping is auto-detected but adjustable.
4. **ML Predictions** — Select target and feature columns, train models, then use the live prediction form.
5. **Data Profiling** — View numeric distributions, categorical stats, outlier reports, and download a CSV summary.

> **No dataset?** The ETL tab has a **Download sample dataset** button to get you started instantly.

---

## 🎨 Design

- **Palette**: Crimson `#8B1A3A` · Cream `#F0E8D8` · Sand `#D4BFA0` · Dark Maroon `#4A1020`
- **Fonts**: Press Start 2P (pixel headings) · Roboto Mono (body)
- **Theme**: Minecraft pixel-art aesthetic — pixel robot mascot, pixel laptop SVG, crispEdges rendering

---

## 👾 Team

| Member | Research Topic |
|--------|----------------|
| M. Shazil Asif | AI-Driven ETL Processes |
| Shifa Mazhar | Predictive Analytics in DW |
| Noor Ul Huda | ML-Based Query Optimization |
| M. Ismail Hafeez | NLP for Warehouse Querying |
| M. Usman Shahid | Deep Learning for DW Design |

**University of Management and Technology** · Data Warehousing & Business Intelligence · 2025

---

## 📝 License

MIT — feel free to fork and extend HANDY for your own data projects.


## Data privacy and evaluation

Use synthetic or appropriately authorized data for demonstrations. Do not upload confidential, medical, or personally identifying records to a public deployment. Reported sample-dataset scores are original project results and have not been independently reproduced. They do not establish production readiness or suitability for consequential decisions.
