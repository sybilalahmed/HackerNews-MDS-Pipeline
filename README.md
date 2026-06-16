# Hacker News Developer Intelligence Platform 

A production-grade, end-to-end **Modern Data Stack (MDS)** pipeline utilizing an **ELT (Extract, Load, Transform)** architecture. The system continuously ingests live developer discourse data, models it into a data warehouse star schema using advanced analytics equations, orchestrates execution dependencies, and serves predictive machine learning metrics via an interactive control panel.

---

## System Architecture Layout
The platform is engineered across three decoupled structural layers:

1. **Ingestion Engine (Python & REST API):** Micro-batch streams data from the live Hacker News API, executing high-performance upsert (`MERGE`) queries into Microsoft SQL Server to manage primary key conflicts natively.
2. **Data Warehouse Modeling (dbt):** Transforms raw staging streams into a structured Star Schema (`dim_posts`, `dim_users`, `fct_engagement`, `fct_post_velocity`). Implements incremental materialization models with volume-capping safeguards.
3. **Orchestration & Analytics Frontend (Prefect & Streamlit):** Prefect acts as the continuous automation driver running on a 10-minute micro-batch interval. Streamlit acts as the presentation canvas displaying regression models and KNN group clustering.

---

## Tech Stack & Core Tooling
* **Language:** Python 3.10+ (Pandas, Scikit-Learn, Plotly)
* **Data Warehouse:** Microsoft SQL Server (SQLEXPRESS01)
* **Transformation:** dbt (Data Build Tool) Core
* **Orchestrator:** Prefect Engine
* **Dashboarding:** Streamlit Enterprise Canvas

---

## Key Dashboard Insights & Use Cases
* **Pipeline Health Monitoring:** Live tracking of system throughput and system ingestion lag (minutes from live post to warehouse entry).
* **Algorithmic Virality Index:** Implements the official Hacker News gravity rank decay algorithm:
  $$Gravity = \frac{Score - 1}{(Age + 2)^{1.8}}$$
* **Predictive Engagement Mapping:** Features a dynamic **K-Nearest Neighbors (KNN)** classifier to cluster posts into engagement tiers, paired with an **Ordinary Least Squares (OLS) Linear Regression** trendline to expose anomalous comment velocity.
* **Tech Radar Analytics:** Tokenizes front-page text streams to track real-time technology keyword densities (`Rust`, `LLM`, `Go`, `AI`).

---

## Local Deployment & Execution Manual

### 1. Clone & Environment Configuration
```bash
git clone [https://github.com/YOUR_USERNAME/HackerNews-MDS-Pipeline.git](https://github.com/YOUR_USERNAME/HackerNews-MDS-Pipeline.git)
cd HackerNews-MDS-Pipeline
python -m venv venv
source venv/bin/activate  # On Windows use: .\venv\Scripts\Activate.ps1
pip install -r requirements.txt
