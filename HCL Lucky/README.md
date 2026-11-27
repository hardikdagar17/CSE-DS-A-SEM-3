# FanPulse: Social Media Engagement Analysis

> **A Strategic Multi-Platform Intelligence Pipeline for Sports & Entertainment Digital Publishing**  
> **Created by Lucky Sharma** | *HCL Tech Data Analyst Assignment*  
> **GitHub Repository:** [hardikdagar17/CSE-DS-A-SEM-3 (branch: lucky-fanpulse)](https://github.com/hardikdagar17/CSE-DS-A-SEM-3/tree/lucky-fanpulse)

---

## 1. Executive Pitch & Overview

In sports and entertainment publishing, digital performance metrics are easily distorted by sudden viral spikes—like an unscripted stoppage-time football goal or a movie sequel teaser drop. When content decisions rely on basic arithmetic averages, rare viral hits mask everyday creative performance, resulting in misallocated production budgets and flawed scheduling.

**FanPulse** solves this challenge by delivering an enterprise-ready analytics framework. Spanning **YouTube**, **Instagram**, and **X**, the pipeline cleans messy multi-platform data, isolates deleted posts, applies strict zero-view null rules, flags viral outliers via **Tukey's Interquartile Range (IQR)** method, and ranks content using **Median Engagement Rates**. 

---

## 2. Problem Statement

Modern sports and entertainment publishers face four distinct analytical bottlenecks:
1. **The Viral Fallacy:** Mega-viral events generate millions of impressions in hours. Relying on average views or mean engagement rates distorts ongoing editorial benchmarks.
2. **Platform Algorithmic Differences:** Content engagement is platform-specific—Instagram drives saves/bookmarks, X drives reposts/shares, and YouTube drives comments. A single aggregate KPI obscures audience intent.
3. **Pipeline Ingestion Noise:** Production data contains failed zero-view uploads, corrupted negative metrics, impossible counts where interactions exceed views, mixed timestamp formats, and copyright-deleted posts.
4. **Publishing Cadence Misalignment:** Publishing times are often based on intuition rather than empirical interaction density across specific day-of-week and hour-of-day windows.

---

## 3. System Architecture

```mermaid
flowchart TD
    A["Raw Ingestion<br/>data/raw/fanpulse_raw_posts.csv<br/>(Injected Dirt & Anomalies)"] --> B["Python Cleaning Pipeline<br/>python/cleaning.py<br/>(Deduplication, Normalization, Sign Fixes)"]
    
    B --> C["Data Governance Audit<br/>data/processed/data_quality_log.csv<br/>docs/DATA_QUALITY_REPORT.md"]
    B --> D["Quarantined Storage<br/>data/processed/deleted_posts.csv<br/>(156 Deleted Posts Excluded)"]
    
    B --> E["Active Clean Dataset<br/>data/processed/posts_clean.csv<br/>(4,994 Active Records)"]
    
    E --> F["Statistical Engine<br/>python/analyze_slots_and_rankings.py<br/>(IQR Viral Outlier Detection, N >= 30 Slots)"]
    
    F --> G["Analytical Outputs"]
    G --> G1["content_type_ranking.csv"]
    G --> G2["best_posting_day_hour_slots.csv"]
    G --> G3["outliers_flagged.csv"]
    
    E --> H["Star Schema Generator<br/>python/export_power_bi_star_schema.py<br/>power_bi/data/*.csv"]
    
    H --> I["Relational Databases<br/>Oracle SQL (sql/oracle/)<br/>SQLite (fanpulse.db)"]
    H --> J["Interactive Web Dashboard<br/>app.py (Flask + Chart.js)<br/>Playwright Demo Video"]
    H --> K["Power BI Data Model<br/>Star Schema (1:N Single Direction)<br/>DAX Production Measures"]
```

---

## 4. Star Schema Architecture

The analytical model follows a Kimball-style Star Schema with one central Fact table and four Dimension tables:

```mermaid
erDiagram
    DIM_PLATFORM ||--o{ FACT_POSTS : "publishes on (1:N)"
    DIM_CONTENT_TYPE ||--o{ FACT_POSTS : "categorizes (1:N)"
    DIM_DATE ||--o{ FACT_POSTS : "published on (1:N)"
    DIM_TIME ||--o{ FACT_POSTS : "published at (1:N)"

    DIM_PLATFORM {
        int platform_id PK
        string platform_name
        string platform_category
        string primary_interaction
    }

    DIM_CONTENT_TYPE {
        int content_type_id PK
        string content_type_name
        string format_type
        string production_tier
    }

    DIM_DATE {
        int date_key PK
        date full_date
        string month_name
        string year_month
        string day_name
        int day_of_week
        int is_weekend
    }

    DIM_TIME {
        int time_hour_key PK
        int hour_of_day
        string day_part
        string time_band_label
    }

    FACT_POSTS {
        string post_id PK
        int platform_id FK
        int content_type_id FK
        int date_key FK
        int time_hour_key FK
        string title
        bigint views
        int likes
        int comments
        int shares
        int saves
        int followers_at_post
        int total_interactions
        decimal engagement_rate
        int is_viral_outlier
        int is_deleted
    }
```

*High-Resolution Architectural Diagram:* [docs/diagrams/star_schema.png](file:///c:/Users/Hardik%20Dagar/OneDrive/Documents/3rd%20sem/HCL%20Lucky/docs/diagrams/star_schema.png)

---

## 5. Technology Stack

- **Data Processing & Analytics:** Python 3.14 (Pandas, NumPy, SciPy)
- **Database & Query Engines:** Oracle SQL (19c/21c/23c compliant DDL, CTEs, Window Functions), SQLite 3 (`fanpulse.db`)
- **Automated Testing & Governance:** Pytest 9.2, Playwright 1.65 (Automated headless browser validation)
- **Business Intelligence & Reporting:** Power BI (Star Schema modeling, DAX measure library, Power Query M)
- **Web Application:** Flask 3.1, Chart.js, HTML5/CSS3 (Consistent dark UI theme)

---

## 6. KPI Framework & Mathematical Formulas

| KPI Name | Business Purpose | Mathematical Formula | SQL Expression (Oracle / SQLite) | DAX Expression (Power BI) |
|:---|:---|:---|:---|:---|
| **Engagement Rate (%)** | Primary metric evaluating interaction density per view. | $\left(\frac{\text{Likes} + \text{Comments} + \text{Shares} + \text{Saves}}{\text{Views}}\right) \times 100$ | `CASE WHEN views = 0 THEN NULL ELSE ROUND((total_interactions * 100.0) / views, 4) END` | `DIVIDE([Total Interactions] * 100, [Total Views], BLANK())` |
| **Average Views** | Measures overall viewership volume. | $\frac{\sum \text{Views}}{N}$ | `ROUND(AVG(views), 0)` | `AVERAGE(Fact_Posts[views])` |
| **Like Ratio (%)** | Measures emotional sentiment. | $\left(\frac{\sum \text{Likes}}{\sum \text{Interactions}}\right) \times 100$ | `ROUND(SUM(likes) * 100.0 / NULLIF(SUM(total_interactions), 0), 2)` | `DIVIDE(SUM(Fact_Posts[likes]) * 100, [Total Interactions], 0)` |
| **Comment Ratio (%)** | Measures conversational depth. | $\left(\frac{\sum \text{Comments}}{\sum \text{Interactions}}\right) \times 100$ | `ROUND(SUM(comments) * 100.0 / NULLIF(SUM(total_interactions), 0), 2)` | `DIVIDE(SUM(Fact_Posts[comments]) * 100, [Total Interactions], 0)` |
| **Share Ratio (%)** | Measures advocacy and virality. | $\left(\frac{\sum \text{Shares}}{\sum \text{Interactions}}\right) \times 100$ | `ROUND(SUM(shares) * 100.0 / NULLIF(SUM(total_interactions), 0), 2)` | `DIVIDE(SUM(Fact_Posts[shares]) * 100, [Total Interactions], 0)` |
| **Save Ratio (%)** | Measures bookmarking intent. | $\left(\frac{\sum \text{Saves}}{\sum \text{Interactions}}\right) \times 100$ | `ROUND(SUM(saves) * 100.0 / NULLIF(SUM(total_interactions), 0), 2)` | `DIVIDE(SUM(Fact_Posts[saves]) * 100, [Total Interactions], 0)` |
| **Posting-Slot Index** | Evaluates slot performance vs channel mean (100 = average). | $\left(\frac{\text{Mean ER}_{\text{Slot}}}{\text{Mean ER}_{\text{Channel}}}\right) \times 100$ | `ROUND((s.slot_mean_er / b.benchmark_mean_er) * 100, 2)` | `DIVIDE([Slot Mean ER %], [Overall Channel Mean ER %], 0) * 100` |
| **Content-Type Rank** | Ranks content on median ER to prevent viral skew. | $\text{DENSE\_RANK}() \text{ on } \text{Median(ER)}$ | `DENSE_RANK() OVER (ORDER BY PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY engagement_rate) DESC)` | `RANKX(ALL(Dim_ContentType[content_type_name]), [Median Engagement Rate %], , DESC, Dense)` |
| **Follower-Adjusted ER** | Normalizes interaction volume to channel size. | $\left(\frac{\text{Interactions}}{\text{Followers}}\right) \times 100$ | `ROUND(AVG((total_interactions * 100.0) / NULLIF(followers_at_post, 0)), 4)` | `DIVIDE([Total Interactions] * 100, SUM(Fact_Posts[followers_at_post]), 0)` |

---

## 7. Edge-Case Handling & Data Governance

| Edge Case | Problem Injected | Pipeline Resolution | Verification Status |
|:---|:---|:---|:---:|
| **Zero Views** | 120 posts had 0 views (drafts / upload failures). | Engagement rate is strictly assigned `NULL`. Excluded from arithmetic means in SQL/DAX. | **Verified (100% Pass)** |
| **Deleted Posts** | 156 posts deleted due to licensing takedowns or moderation. | Quarantined in `deleted_posts.csv`. Exactly 0 records leaked into `Fact_Posts`. | **Verified (100% Pass)** |
| **Viral Outliers** | 388 outlier posts skewed simple averages. | Flagged using Tukey's IQR rule on active views ($Q3 + 1.5 \times IQR = 82,853$ views). Dual baseline reported. | **Verified (100% Pass)** |
| **Corrupted Totals** | 43 posts had interactions exceeding views. | Re-scaled interaction metrics proportionally to realistic threshold ($\le 35\%$ of views). | **Verified (100% Pass)** |
| **Date Inconsistencies**| 620 mixed date format rows (slashes, AM/PM, ISO-T). | Normalized to standardized ISO 8601 (`YYYY-MM-DD HH:MM:SS`). | **Verified (100% Pass)** |

---

## 8. Key Analytical Findings

1. **Viral Reach Concentration:** 388 viral posts (7.77% of content) generate **176,966,241 views** (**58.18% of all impressions**) and 18.3M interactions. Removing outliers reveals the true organic baseline: **28,335 average views** with a **10.12% median ER**.
2. **Content Leaderboard (Median ER):** Short-form video (**Reel/Short:** 10.14% Median ER across 1,178 posts and 73.1M views) and **Trailers** (10.14% Median ER across 379 posts) outperform long-form interviews (10.08%) and polls (9.96%).
3. **Peak Timing Slots ($N \ge 30$):** **Sunday 00:00 (Midnight)** achieves the highest engagement (**10.75% Median ER**, 7.86M views), followed by **Sunday 19:00 (10.61% Median ER)** and **Saturday 12:00 (10.52% Median ER)**.
4. **Platform Dynamics:** Instagram commands the highest reach (137.5M views) and bookmarking rate (**13.20% Saves**); X drives viral amplification (**16.29% Shares/Reposts**); YouTube drives community debate (**10.89% Comments**).

---

## 9. Dashboard Preview

The interactive dashboard provides real-time slicers, 3-level drill-down, a 7x24 heatmap matrix, and outlier toggles:

![FanPulse Dashboard Preview](docs/screenshots/01_full_dashboard_overview.png)

*Additional Full-Page Captures:*
- [Instagram Filtered View](docs/screenshots/02_platform_filtered_instagram.png)
- [Without Outliers Baseline View](docs/screenshots/03_outlier_toggle_without.png)
- [Drill-Down to Content Types](docs/screenshots/04_drilldown_content_types.png)
- [Drill-Down to Individual Posts](docs/screenshots/05_drilldown_post_level.png)
- [Day-by-Hour Heatmap Matrix](docs/screenshots/06_heatmap_and_top_posts.png)

---

## 10. Setup and Execution Steps

### Step 1: Clone Repository & Install Dependencies
```powershell
git clone https://github.com/hardikdagar17/CSE-DS-A-SEM-3.git
cd "CSE-DS-A-SEM-3/HCL Lucky"
pip install -r requirements.txt
```

### Step 2: Run End-to-End Automated Pipeline
```powershell
python run_pipeline.py
# Or on Windows:
run_all.bat
```

### Step 3: Launch Interactive Web Dashboard
```powershell
python app.py
# Navigate to http://127.0.0.1:5000 in your browser
```

### Step 4: Run Verification Tests
```powershell
pytest tests/test_verification.py -v
```

---

## 11. Folder Structure

```
HCL Lucky/
├── app.py                              # Interactive Flask web dashboard
├── requirements.txt                    # Project dependencies
├── .gitignore                          # Clean repository ignore rules
├── LICENSE                             # Project permissive license
├── run_pipeline.py                     # Master pipeline execution script
├── run_all.bat                         # Windows batch runner
├── fanpulse.db                         # SQLite database with Star Schema & Views
│
├── data/
│   ├── raw/
│   │   └── fanpulse_raw_posts.csv      # Raw dataset with injected dirt (5,200 rows)
│   └── processed/
│       ├── posts_clean.csv             # Cleaned active posts (4,994 rows)
│       ├── deleted_posts.csv           # Quarantined deleted posts (156 rows)
│       ├── outliers_flagged.csv        # Flagged viral outlier posts (388 rows)
│       ├── data_quality_log.csv        # Atomic issue-by-issue audit log
│       ├── content_type_ranking.csv    # Official ranking by Median ER
│       ├── best_posting_day_hour_slots.csv # Statistically validated slots (N >= 30)
│       ├── best_posting_day.csv        # Marginal day ranking
│       └── best_posting_hour.csv       # Marginal hour ranking
│
├── sql/
│   ├── oracle/
│   │   ├── 01_ddl.sql                  # Oracle DDL (tables, keys, constraints, indexes)
│   │   ├── 02_load.sql                 # SQL*Loader and seed scripts
│   │   ├── 03_queries.sql              # 10 advanced analytical queries (CTEs, window funcs)
│   │   └── 04_views.sql                # Production analytical views
│   └── sqlite/
│       ├── 01_ddl.sql                  # SQLite equivalent DDL
│       ├── 02_load.sql                 # SQLite load script
│       ├── 03_queries.sql              # SQLite 10-query validation suite
│       └── 04_views.sql                # SQLite analytical views
│
├── power_bi/
│   ├── PowerBI_Dashboard_Guide.md      # Exact click-by-click build guide for .pbix
│   ├── dax_measures.dax                # Full DAX measures library
│   └── data/
│       ├── Fact_Posts.csv              # Fact table for Power BI
│       ├── Dim_Platform.csv            # Platform dimension
│       ├── Dim_ContentType.csv         # Content Type dimension
│       ├── Dim_Date.csv                # Date dimension
│       └── Dim_Time.csv                # Time dimension
│
├── notebooks/
│   └── 01_cleaning_eda.ipynb           # Jupyter notebook for cleaning & EDA
│
├── python/
│   ├── cleaning.py                     # Main data cleaning & quality logger
│   ├── generate_dirty_data.py          # Synthetic generator with injected dirt
│   ├── analyze_slots_and_rankings.py   # Slot analysis (N >= 30) & content ranking
│   ├── export_power_bi_star_schema.py  # Power BI Star Schema CSV exporter
│   ├── generate_star_schema_diagram.py # Matplotlib visual diagram generator
│   └── capture_screenshots_and_demo.py # Playwright automated screenshot & demo recorder
│
├── tests/
│   ├── verify_10_posts.csv             # 10 audited sample posts with hand calculations
│   └── test_verification.py            # Pytest test suite (11/11 passing)
│
└── docs/
    ├── DATA_QUALITY_REPORT.md          # Before/after data quality audit report
    ├── VERIFICATION_REPORT.md          # 10-post formula verification audit
    ├── PROBLEM_STATEMENT_AND_KPIs.md   # Problem statement & complete KPI table
    ├── INSIGHTS_SUMMARY.md             # 6 analytical findings with real data & recommendations
    ├── diagrams/
    │   └── star_schema.png             # Rendered Star Schema architecture diagram
    ├── screenshots/                    # Full-page Playwright captures
    │   ├── 01_full_dashboard_overview.png
    │   ├── 02_platform_filtered_instagram.png
    │   ├── 03_outlier_toggle_without.png
    │   ├── 04_drilldown_content_types.png
    │   ├── 05_drilldown_post_level.png
    │   └── 06_heatmap_and_top_posts.png
    └── demo/
        ├── dashboard_demo.webm         # Screen video recording of web dashboard
        └── DEMO_SCRIPT.md              # 3-4 minute presenter narration script
```

---

## 12. Deliverables Checklist Mapped to Project Brief

| Brief Requirement | Deliverable Asset | Status | Notes |
|:---|:---|:---:|:---|
| **Python cleans posts data** | `python/cleaning.py` | **DONE** | Deduplication, casing, missing values, date parsing. |
| **SQL queries calculate engagement rate** | `sql/oracle/03_queries.sql`, `sql/sqlite/03_queries.sql` | **DONE** | 10 advanced queries using CTEs, window functions. |
| **Power BI shows content dashboard** | `power_bi/PowerBI_Dashboard_Guide.md`, `power_bi/dax_measures.dax` | **DONE** | Click-by-click `.pbix` guide + DAX library. |
| **Power BI file (.pbix)** | Power BI Desktop build | *Needs Lucky* | Follow click-by-click steps in `PowerBI_Dashboard_Guide.md`. |
| **Power BI demo narration video** | Narration recording | *Needs Lucky* | Use word-for-word script in `docs/demo/DEMO_SCRIPT.md`. |
| **Injected dirt dataset (~5,000 posts)** | `data/raw/fanpulse_raw_posts.csv` | **DONE** | 5,200 records with all requested anomalies. |
| **Zero views handling (NULL rate)** | `posts_clean.csv`, `sql/oracle/03_queries.sql` | **DONE** | Strictly set to `NULL`, excluded from averages. |
| **Deleted posts quarantined** | `data/processed/deleted_posts.csv` | **DONE** | 156 posts isolated, 0 leaked into active facts. |
| **Viral outliers via IQR method** | `data/processed/outliers_flagged.csv` | **DONE** | $Q3 + 1.5 \times IQR$ threshold ($82,853$ views). |
| **Formula verification on 10 posts** | `tests/verify_10_posts.csv`, `tests/test_verification.py` | **DONE** | 11/11 tests passed in Pytest with exact match. |
| **Best posting day and hour ($N \ge 30$)** | `data/processed/best_posting_day_hour_slots.csv` | **DONE** | Sunday 00:00 (10.75%) & Sunday 19:00 (10.61%). |
| **Top content types ranked on MEDIAN rate** | `data/processed/content_type_ranking.csv` | **DONE** | Reels/Shorts #1 (10.14%), Trailers #2 (10.14%). |
| **Interactive web dashboard** | `app.py`, `docs/screenshots/` | **DONE** | Flask + Chart.js with slicers, drill-down, heatmap. |
| **Recorded screen demo video** | `docs/demo/dashboard_demo.webm` | **DONE** | Playwright video capture of live dashboard. |
| **Star Schema diagram & CSV exports** | `docs/diagrams/star_schema.png`, `power_bi/data/` | **DONE** | Rendered diagram and 5 clean Star Schema CSVs. |
| **Executive Insights Summary** | `docs/INSIGHTS_SUMMARY.md` | **DONE** | 6 empirical findings with real numbers and recommendations. |

---

*Project engineered autonomously for the HCL Tech Data Analyst assignment.*  
**Created by Lucky Sharma**
