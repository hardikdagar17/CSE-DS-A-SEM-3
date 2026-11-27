# FanPulse: Problem Statement, KPI Framework & Star Schema Architecture
**Author:** Lucky Sharma | **Assignment:** HCL Tech Data Analyst Assignment  
**Domain:** Sports & Entertainment Social Media Engagement Intelligence  

---

## 1. Problem Statement

### 1.1 Business Background & Context
In the fast-moving Sports and Entertainment media sector, digital audiences engage across fragmented platforms (**YouTube**, **Instagram**, and **X**). Digital publishers publish diverse content formats—including real-time *Match Highlights*, short-form vertical videos (*Reels/Shorts*), *Memes*, long-form *Interviews*, *Trailers*, interactive *Polls*, and *Live Streams*.

### 1.2 Core Business Challenges
1. **The Viral Fallacy:** Mega-viral events (e.g., an unscripted stoppage-time football goal or a movie sequel trailer drop) generate millions of impressions in hours. When evaluated using traditional arithmetic averages, these rare viral spikes obscure regular day-to-day audience health and lead to misguided production budget allocations.
2. **Platform Algorithmic Differences:** Different social networks foster distinct user behaviors (e.g., Instagram drives bookmarks/saves, X drives reposts/shares, YouTube drives watch-time and comments). A one-size-fits-all metric fails to capture true platform resonance.
3. **Data Quality & Dirty Pipeline Realities:** Production social analytics pipelines ingest messy data containing zero-view failed uploads, corrupted negative metrics, inconsistent totals where interactions exceed views, mixed timestamp formats, casing discrepancies, and deleted/quarantined posts.
4. **Publishing Cadence Optimization:** Content teams frequently publish based on intuition rather than empirical interaction density across day-of-week and hour-of-day slots.

### 1.3 Strategic Objectives
- Build an enterprise-grade analytics engine in **Python**, **Oracle/SQLite SQL**, and **Power BI**.
- Implement non-parametric metrics (e.g., **Median Engagement Rate**) to rank content formats impartially.
- Isolate deleted posts in quarantined tables and strictly assign `NULL` to zero-view posts.
- Detect viral outliers via **Tukey's IQR method** on views to report dual-baseline scorecards (With vs. Without Outliers).
- Discover statistically validated peak publishing windows ($N \ge 30$ posts).

---

## 2. Comprehensive KPI Definition & Expression Matrix

| KPI Name | Business Purpose / Objective | Mathematical Formula | Data Source Table | SQL Expression (Oracle / ANSI) | DAX Expression (Power BI) |
|:---|:---|:---|:---|:---|:---|
| **Engagement Rate (%)** | Measures post interaction density per view. Guards against division by zero. | $\left(\frac{\text{Likes} + \text{Comments} + \text{Shares} + \text{Saves}}{\text{Views}}\right) \times 100$ | `FACT_POSTS` | `CASE WHEN views = 0 THEN NULL ELSE ROUND(((likes + comments + shares + saves) * 100.0) / views, 4) END` | `DIVIDE([Total Interactions] * 100, [Total Views], BLANK())` |
| **Average Views** | Tracks aggregate viewing volume and reach across content formats. | $\frac{\sum \text{Views}}{\text{Post Count}}$ | `FACT_POSTS` | `ROUND(AVG(views), 0)` | `AVERAGE(Fact_Posts[views])` |
| **Like Ratio (%)** | Evaluates quick emotional sentiment and passive affinity. | $\left(\frac{\sum \text{Likes}}{\sum \text{Total Interactions}}\right) \times 100$ | `FACT_POSTS` | `ROUND(SUM(likes) * 100.0 / NULLIF(SUM(total_interactions), 0), 2)` | `DIVIDE(SUM(Fact_Posts[likes]) * 100, [Total Interactions], 0)` |
| **Comment Ratio (%)** | Gauges active audience discussion and conversational depth. | $\left(\frac{\sum \text{Comments}}{\sum \text{Total Interactions}}\right) \times 100$ | `FACT_POSTS` | `ROUND(SUM(comments) * 100.0 / NULLIF(SUM(total_interactions), 0), 2)` | `DIVIDE(SUM(Fact_Posts[comments]) * 100, [Total Interactions], 0)` |
| **Share Ratio (%)** | Measures virality, social amplification, and advocate willingness to repost. | $\left(\frac{\sum \text{Shares}}{\sum \text{Total Interactions}}\right) \times 100$ | `FACT_POSTS` | `ROUND(SUM(shares) * 100.0 / NULLIF(SUM(total_interactions), 0), 2)` | `DIVIDE(SUM(Fact_Posts[shares]) * 100, [Total Interactions], 0)` |
| **Save Ratio (%)** | Tracks high-intent bookmarking for long-term reference (re-watch value). | $\left(\frac{\sum \text{Saves}}{\sum \text{Total Interactions}}\right) \times 100$ | `FACT_POSTS` | `ROUND(SUM(saves) * 100.0 / NULLIF(SUM(total_interactions), 0), 2)` | `DIVIDE(SUM(Fact_Posts[saves]) * 100, [Total Interactions], 0)` |
| **Posting-Slot Performance Index** | Normalizes specific (Day, Hour) engagement against overall average (100 = Baseline). | $\left(\frac{\text{Mean ER}_{\text{Slot}}}{\text{Mean ER}_{\text{Overall}}}\right) \times 100$ | `FACT_POSTS`, `DIM_DATE`, `DIM_TIME` | `ROUND((AVG(engagement_rate) / (SELECT AVG(engagement_rate) FROM FACT_POSTS WHERE views > 0)) * 100, 2)` | `DIVIDE([Slot Mean ER %], [Overall Channel Mean ER %], 0) * 100` |
| **Content-Type Rank** | Ranks content types on MEDIAN rate to prevent viral post skew. | $\text{DENSE\_RANK}() \text{ on } \text{Median(ER)}$ | `FACT_POSTS`, `DIM_CONTENT_TYPE` | `DENSE_RANK() OVER (ORDER BY PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY engagement_rate) DESC)` | `RANKX(ALL(Dim_ContentType[content_type_name]), [Median Engagement Rate %], , DESC, Dense)` |
| **Follower-Adjusted Engagement Rate** | Measures community activation efficiency relative to total audience size. | $\left(\frac{\text{Total Interactions}}{\text{Followers at Post}}\right) \times 100$ | `FACT_POSTS` | `ROUND(AVG((total_interactions * 100.0) / NULLIF(followers_at_post, 0)), 4)` | `DIVIDE([Total Interactions] * 100, SUM(Fact_Posts[followers_at_post]), 0)` |
| **Viral Outlier Flag** | Tags views exceeding Tukey's upper boundary ($Q3 + 1.5 \times IQR$). | $\text{Views} > Q3 + 1.5 \times (Q3 - Q1)$ | `FACT_POSTS` | `CASE WHEN views > 82853 THEN 1 ELSE 0 END` | `IF(Fact_Posts[views] > [IQR Threshold], 1, 0)` |

---

## 3. Star Schema Architecture

To support high-performance analytical queries and interactive Power BI exploration, the data model follows a **Star Schema** with one central Fact table and four Dimension tables.

### 3.1 Entity Relationship (Mermaid Diagram)

```mermaid
erDiagram
    DIM_PLATFORM ||--o{ FACT_POSTS : "publishes on"
    DIM_CONTENT_TYPE ||--o{ FACT_POSTS : "categorizes"
    DIM_DATE ||--o{ FACT_POSTS : "published on"
    DIM_TIME ||--o{ FACT_POSTS : "published at"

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
        int calendar_year
        int calendar_quarter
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
        string hashtags
        timestamp posted_at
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

### 3.2 Visual Architecture Diagram

The Star Schema diagram has been rendered and saved as a high-resolution artifact:

![Star Schema Diagram](diagrams/star_schema.png)

*Direct path:* [docs/diagrams/star_schema.png](file:///c:/Users/Hardik%20Dagar/OneDrive/Documents/3rd%20sem/HCL%20Lucky/docs/diagrams/star_schema.png)

---

## 4. Star Schema Data Dictionary

| Table | Type | Role | Grain | Row Count |
|:---|:---|:---|:---|---:|
| `FACT_POSTS` | Fact Table | Stores cleansed active post metrics and interaction measures | 1 row per social media post publication | 4,994 |
| `DIM_PLATFORM` | Dimension Table | Conformed dimension describing social channels | 1 row per social media platform | 3 |
| `DIM_CONTENT_TYPE` | Dimension Table | Conformed dimension describing production formats | 1 row per content format | 8 |
| `DIM_DATE` | Dimension Table | Time-intelligence calendar dimension | 1 row per calendar day | 376 |
| `DIM_TIME` | Dimension Table | 24-hour cycle and day-part dimension | 1 row per hour of day (0-23) | 24 |

---

## 5. Summary of Analytical Governance Rules

1. **Zero Views Rule:** Posts where $\text{Views} = 0$ receive an `engagement_rate` of `NULL`. In SQL aggregations, `NULLIF(views, 0)` is used to prevent `#DIV/0!`.
2. **Deleted Posts Policy:** Posts with `is_deleted = 1` are permanently routed into `deleted_posts.csv` and are barred from joining `FACT_POSTS`.
3. **Dual Baseline Scoring:** KPIs are evaluated across two operational views:
   - **Baseline Performance:** Excludes the 388 viral outliers to evaluate daily production standards.
   - **Total Sponsor Reach:** Includes all active posts for executive audience valuation.
