# FanPulse: Social Media Engagement Analysis (Sports & Entertainment)

**Author:** Lucky Sharma  
**Context:** HCL Tech Data Analyst Assignment  
**Domain:** Sports & Entertainment Social Media Engagement Intelligence  
**Tech Stack:** Python 3.14 (Pandas, NumPy, SQLite3), SQL (ANSI/SQLite DDL & Analytical Queries), Power BI (DAX, Star Schema Modeling), HTML5/JS Interactive Dashboard  

---

## 1. Executive Summary

**FanPulse** is an end-to-end data analytics project engineered to analyze social media performance across **YouTube**, **Instagram**, and **X** for a high-growth Sports & Entertainment digital publisher. The pipeline ingests, cleans, validates, and models 5,000 multi-platform posts over a 12-month timeline, strictly isolating edge cases (zero-view posts, deleted posts, viral outliers) and ranking content performance using robust non-parametric statistics.

### Key Analytical Takeaways
1. **Content Ranking by Median Engagement Rate:** Short-form video (**Reel/Short**, Median ER: **10.46%**) and **Meme** formats (Median ER: **10.19%**) yield the highest organic fan engagement, outperforming long-form assets despite high raw view counts on Trailers and Match Highlights.
2. **Optimal Publishing Windows:** The single highest engagement window is **Sunday at 10:00 AM (12.37% Median ER)**, followed by **Tuesday at 00:00 AM (12.24% Median ER)** and **Monday at 05:00 AM (11.95% Median ER)**. Overall across days, **Wednesday (9.47% Mean ER)** and **Tuesday (9.39% Mean ER)** offer the most consistent weekday performance.
3. **Viral Outlier Impact (IQR Method):** While viral outliers comprise only **7.62% of posts** (364 posts exceeding the IQR view threshold of 97,099 views), they generate **54.4% of all impressions** (168.2M out of 309.1M total views). Excluding viral outliers establishes the true organic baseline: **31,941 average views** with a **9.10% mean engagement rate**.
4. **Data Governance & Compliance:** Zero-view posts (58 records) strictly yield `NULL` engagement rates (excluded from averages), and deleted posts (170 records) are partitioned into an isolated archival table (`posts_deleted`) to avoid skewing operational KPIs.

---

## 2. Project Architecture & Directory Structure

```
c:\Users\Hardik Dagar\OneDrive\Documents\3rd sem\HCL Lucky\
│
├── data/
│   ├── raw/
│   │   └── fanpulse_raw_posts.csv          # 5,000 seeded synthetic multi-platform posts
│   └── processed/
│       ├── fanpulse_master_clean.csv       # Cleaned dataset with flags and rates
│       ├── posts_active.csv                # 4,830 active posts (is_deleted = 0)
│       ├── posts_deleted.csv               # 170 quarantined deleted posts (is_deleted = 1)
│       ├── verification_sample_10.csv      # 10-post acceptance verification dataset
│       ├── content_type_ranking.csv        # Content ranking by median engagement rate
│       └── day_hour_performance.csv        # 7x24 Day-Hour performance metrics
│
├── sql/
│   ├── 00_schema.sql                       # Database DDL with indexes and constraints
│   ├── 02_verify_engagement_rate_10_posts.sql  # SQL acceptance criteria 1 query
│   ├── 03_outlier_impact_analysis.sql      # KPIs WITH and WITHOUT viral outliers
│   ├── 04_content_type_ranking.sql         # Content ranking on MEDIAN rate
│   ├── 05_best_posting_day_and_hour.sql    # Peak day and hour queries
│   ├── 06_platform_performance.sql         # Platform decomposition & mix
│   └── 07_data_quality_audit.sql           # Integrity, NULL rate & isolation checks
│
├── src/
│   ├── generate_data.py                    # Seeded synthetic dataset generator (Seed: 42)
│   ├── clean_data.py                       # Python cleaning pipeline & SQLite builder
│   ├── run_sql_analysis.py                 # Automated SQL query executor & test runner
│   ├── export_dashboard_data.py            # JSON data exporter for visual dashboard
│   └── verify_all.py                       # Comprehensive acceptance test suite
│
├── powerbi/
│   ├── data_model.md                       # Star Schema & dimensional relationships
│   ├── measures.dax                        # Production DAX measures library
│   └── power_bi_template_spec.md           # 3-page executive dashboard visual spec
│
├── dashboard/
│   ├── index.html                          # Standalone interactive Power BI-style dashboard
│   └── dashboard_data.json                 # Pre-aggregated payload for offline dashboard
│
├── reports/
│   ├── data_quality_report.json            # Machine-readable DQ audit report
│   └── executive_summary.md                # Strategic insights & executive briefing
│
├── fanpulse.db                             # Production SQLite database (populated)
└── README.md                               # Project documentation
```

---

## 3. Acceptance Criteria Verification

### Acceptance Criteria 1: Engagement Rate Formula Documented & Verified (10 Posts)

#### Mathematical Formula Definition
$$\text{Engagement Rate (\%)} = \left( \frac{\text{Likes} + \text{Comments} + \text{Shares} + \text{Saves}}{\text{Views}} \right) \times 100$$

- **Zero-Views Rule:** When $\text{Views} = 0$, the rate evaluates strictly to `NULL` (or `NaN` in Python / `BLANK()` in DAX), is excluded from all averages, and is logged in the Data Quality report.

#### 10-Post Verification Audit Results
Verified with 4-decimal precision against hand calculations:

| # | Post ID | Platform | Content Type | Views | Total Int. (L+C+S+Sv) | SQL / Pipeline ER | Hand Calculated ER | Status |
|:---:|:---:|:---:|:---:|---:|---:|---:|---:|:---:|
| 1 | `FP_03657` | X | Meme | 0 | 0 | `NULL` | `NULL` | **VERIFIED (Zero views -> NULL)** |
| 2 | `FP_01541` | Instagram | Reel/Short | 109,721 | 10,500 | 9.5697% | 9.5697% | **VERIFIED (Exact Match)** |
| 3 | `FP_04102` | Instagram | Reel/Short | 65,634 | 7,665 | 11.6784% | 11.6784% | **VERIFIED (Exact Match)** |
| 4 | `FP_02013` | Instagram | Match Highlights | 20,536 | 2,130 | 10.3720% | 10.3720% | **VERIFIED (Exact Match)** |
| 5 | `FP_03250` | X | Reel/Short | 21,004 | 2,790 | 13.2832% | 13.2832% | **VERIFIED (Exact Match)** |
| 6 | `FP_02306` | YouTube | Live Stream | 6,378 | 578 | 9.0624% | 9.0624% | **VERIFIED (Exact Match)** |
| 7 | `FP_04445` | Instagram | Behind the Scenes | 11,260 | 1,003 | 8.9076% | 8.9076% | **VERIFIED (Exact Match)** |
| 8 | `FP_00703` | YouTube | Poll | 41,958 | 2,312 | 5.5103% | 5.5103% | **VERIFIED (Exact Match)** |
| 9 | `FP_02655` | Instagram | Behind the Scenes | 23,256 | 2,566 | 11.0337% | 11.0337% | **VERIFIED (Exact Match)** |
| 10 | `FP_02028` | Instagram | Reel/Short | 10,622 | 1,380 | 12.9919% | 12.9919% | **VERIFIED (Exact Match)** |

*Result:* **10 / 10 Posts Verified Successfully (100% Pass Rate).**

---

### Acceptance Criteria 2: Best Posting Day and Hour Found

Granular analysis was performed across: (A) Specific Day + Hour windows, (B) Marginal Day of Week performance, and (C) Marginal Hour of Day performance.

#### A. Top 5 Specific Publishing Windows (Day + Hour Matrix)
| Rank | Day of Week | Hour of Day | Post Count | Total Views | Median ER (%) | Mean ER (%) |
|:---:|:---|:---:|---:|---:|---:|---:|
| **1** | **Sunday** | **10:00 AM** | 8 | 300,932 | **12.37%** | 12.04% |
| **2** | **Tuesday** | **00:00 AM** | 7 | 155,069 | **12.24%** | 10.66% |
| **3** | **Monday** | **05:00 AM** | 7 | 190,022 | **11.95%** | 11.17% |
| **4** | **Sunday** | **16:00 PM** | 9 | 485,641 | **11.22%** | 10.49% |
| **5** | **Monday** | **23:00 PM** | 7 | 150,585 | **11.01%** | 10.12% |

#### B. Marginal Day-of-Week Ranking
| Day of Week | Active Posts | Total Views | Avg Views / Post | Mean ER (%) | Aggregate ER (%) |
|:---|---:|---:|---:|---:|---:|
| **Wednesday** | 224 | 19,294,943 | 86,138 | **9.47%** | 9.80% |
| **Tuesday** | 230 | 9,804,129 | 42,627 | **9.39%** | 10.10% |
| **Monday** | 236 | 20,020,952 | 84,835 | **9.34%** | 9.20% |
| **Sunday** | 1,043 | 68,468,222 | 65,645 | **9.22%** | 9.25% |
| **Thursday** | 1,039 | 72,293,932 | 69,580 | **9.12%** | 9.03% |
| **Friday** | 1,004 | 50,389,533 | 50,189 | **9.00%** | 9.02% |
| **Saturday** | 998 | 68,820,195 | 68,958 | **8.97%** | 9.24% |

#### C. Top 5 Marginal Hours of Day
1. **00:00 (Midnight):** 9.90% Mean ER (32,332 avg views)
2. **10:00 AM:** 9.80% Mean ER (37,154 avg views)
3. **03:00 AM:** 9.73% Mean ER (103,577 avg views)
4. **05:00 AM:** 9.57% Mean ER (70,263 avg views)
5. **16:00 PM:** 9.54% Mean ER (100,351 avg views)

---

### Acceptance Criteria 3: Top Content Types Ranked on MEDIAN Rate

To satisfy the core requirement that **one viral post must not distort content rankings**, content types were ranked on **Median Engagement Rate** rather than arithmetic mean.

| Rank | Content Type | Active Posts | Total Views | Median Views | **Median ER (%) [Rank Metric]** | Mean ER (%) | Standard Dev | IQR |
|:---:|:---|---:|---:|---:|---:|---:|---:|---:|
| **1** | **Reel/Short** | 1,143 | 75,658,898 | 29,811 | **10.4637%** | 10.7692% | 2.64 | 3.59 |
| **2** | **Meme** | 584 | 38,520,906 | 29,225 | **10.1855%** | 10.4879% | 2.57 | 3.34 |
| **3** | **Behind the Scenes** | 539 | 28,779,369 | 26,217 | **9.6689%** | 10.1071% | 2.77 | 3.89 |
| **4** | **Match Highlights** | 894 | 69,106,820 | 35,969 | **8.7158%** | 8.8319% | 2.08 | 3.02 |
| **5** | **Trailer** | 385 | 33,463,718 | 35,842 | **8.5780%** | 8.8651% | 2.18 | 2.74 |
| **6** | **Live Stream** | 383 | 19,830,837 | 25,779 | **7.0751%** | 7.2380% | 1.75 | 2.41 |
| **7** | **Interview** | 570 | 26,791,381 | 19,496 | **6.6564%** | 6.7277% | 1.64 | 2.12 |
| **8** | **Poll** | 276 | 16,939,977 | 19,368 | **6.2283%** | 6.4148% | 1.54 | 2.19 |

> **Analytical Note:** Notice that *Match Highlights* and *Trailers* command high view counts (69.1M and 33.5M views), but their Median Engagement Rates rank 4th and 5th. Ranking by Median successfully protects the business from over-allocating budget to production-heavy formats that have lower relative audience interaction.

---

## 4. Edge Cases & Data Quality Audit

| Edge Case | Requirement | Implementation & Results | Compliance Status |
|:---|:---|:---|:---:|
| **Zero Views** | Rate must be `NULL`, excluded from averages, and logged in DQ report. | 58 posts (1.16% of total) have 0 views. `engagement_rate` is strictly `NULL` in SQL/Python/DAX. Average calculations automatically exclude them. | **PASS (100%)** |
| **Deleted Posts** | Kept in a separate table, excluded from operational KPIs. | 170 posts (3.40% of total) are archived in `posts_deleted`. Exactly 0 deleted posts leak into `posts_active`. | **PASS (100%)** |
| **Viral Outliers** | Flagged using IQR method on views. Report KPIs both with and without them. | IQR parameters calculated on active posts ($Q1 = 16,688$, $Q3 = 48,853$, $IQR = 32,164$, Upper Threshold = $97,099$). Flagged 364 posts ($7.62\%$). | **PASS (100%)** |

### KPI Impact: With vs. Without Viral Outliers
| KPI Dimension | With Viral Outliers (All Active) | Without Viral Outliers (Typical Baseline) | Viral Outliers Only |
|:---|---:|---:|---:|
| **Post Count** | 4,774 | 4,410 | 364 (7.62%) |
| **Total Views** | 309,091,906 | 140,857,690 | 168,234,216 (**54.4%**) |
| **Total Interactions** | 28,491,241 | 13,026,389 | 15,464,852 (**54.3%**) |
| **Average Views / Post** | 64,745 | 31,941 | 462,182 |
| **Mean Engagement Rate** | 9.13% | 9.10% | 9.44% |
| **Median Engagement Rate** | 8.87% | 8.84% | 9.24% |

---

## 5. Platform Mechanics Deep Dive

| Platform | Active Posts | Total Views | Mean ER (%) | % Likes | % Comments | % Shares (Reposts) | % Saves | Viral Outlier Count |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Instagram** | 1,964 | 120,040,947 | **10.14%** | 61.04% | 9.60% | 12.30% | **17.05%** | 156 |
| **YouTube** | 1,463 | 101,161,065 | **8.73%** | 59.38% | 13.19% | 16.74% | 10.69% | 135 |
| **X** | 1,347 | 87,889,894 | **8.08%** | 51.54% | **13.76%** | **31.93%** | 2.77% | 73 |

- **Instagram:** Leads in overall engagement rate and bookmarking behavior (**17.05% Saves**), driven by Reels and behind-the-scenes aesthetics.
- **X (Twitter):** Amplification-heavy platform where **Shares/Reposts comprise 31.93%** of all interactions.
- **YouTube:** High conversation driver (**13.19% Comments**) and strong watch-later save behavior.

---

## 6. How to Run & Verify Everything

### 1. Execute Data Cleaning Pipeline
```powershell
python src/clean_data.py
```

### 2. Execute SQL Analytics Suite
```powershell
python src/run_sql_analysis.py
```

### 3. Run Acceptance Criteria Test Suite
```powershell
python src/verify_all.py
```

### 4. Launch Interactive Power BI Dashboard
Open `dashboard/index.html` in any browser or launch a local server:
```powershell
python -m http.server 8080 --directory dashboard
```
Then navigate to `http://localhost:8080`.
