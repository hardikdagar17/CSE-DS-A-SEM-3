# FanPulse: Power BI Dashboard Visual Design & Implementation Guide
**Author:** Lucky Sharma | **Assignment:** HCL Tech Data Analyst  
**Domain:** Sports & Entertainment Social Media Engagement Analysis  

---

## 1. Executive Summary & Canvas Layout

The Power BI report consists of **three interactive pages** tailored for content strategists, executive leadership, and social media managers.

| Page | Title | Focus & Core Questions Answered |
|:---|:---|:---|
| **Page 1** | **Executive KPI & Outlier Impact** | What is our aggregate audience engagement, and how much do viral outliers distort our core metrics? |
| **Page 2** | **Content Strategy & Platform Mix** | What content types perform best on median engagement rate, and how do platform algorithms differ? |
| **Page 3** | **Publishing Timing Optimizer & Heatmap**| What are the optimal days and hours to publish content to maximize reach and response? |

---

## 2. Page 1: Executive KPI & Outlier Impact

### Visual Layout & Configuration

```
+---------------------------------------------------------------------------------------------------+
|  [Header / Brand Banner] FanPulse Social Media Intelligence | Domain: Sports & Entertainment       |
|  Filters: Platform (YouTube, Instagram, X) | Date Range Slider | Outlier Slicer (All / Excl. Viral)|
+-------------------+-------------------+-------------------+-------------------+-------------------+
| [Card 1]          | [Card 2]          | [Card 3]          | [Card 4]          | [Card 5]          |
| Total Active Posts| Total Views       | Total Interactions| Mean Eng. Rate    | Median Eng. Rate  |
| 4,830             | 309.1M            | 28.5M             | 9.13%             | 8.87%             |
+-------------------+-------------------+-------------------+-------------------+-------------------+
| [Visual 1: Clustered Column Chart]                        | [Visual 2: KPI Impact Waterfall]      |
| Monthly Views & Interactions Trend (12 Months)            | Baseline vs Viral Outlier Impact      |
| X-Axis: YearMonth                                         | Total Views: 140.9M -> +168.2M (Viral)|
| Y-Axis (Left): Total Views (Area/Bar)                     | Eng. Rate: 9.10% -> 9.13%             |
| Y-Axis (Right): Mean Engagement Rate (Line)               | Viral Post Share: 7.6% of posts       |
+-----------------------------------------------------------+---------------------------------------+
| [Visual 3: Data Quality Callout Banner]                                                           |
| Quarantined Deleted Posts: 170 (Excluded from KPIs) | Zero-View Posts: 58 (ER set to NULL)        |
+---------------------------------------------------------------------------------------------------+
```

---

## 3. Page 2: Content Strategy & Platform Intelligence

### Visual Layout & Configuration

```
+---------------------------------------------------------------------------------------------------+
|  [Visual 1: Clustered Bar Chart - Core Acceptance Criteria 3]                                     |
|  Content Type Ranking by MEDIAN Engagement Rate (Ranked 1 to 8)                                   |
|  - Reel/Short: 10.46% (Median) | 10.77% (Mean)                                                    |
|  - Meme: 10.19% (Median) | 10.49% (Mean)                                                          |
|  - Behind the Scenes: 9.67% (Median) | 10.11% (Mean)                                              |
|  - Match Highlights: 8.72% (Median) | 8.83% (Mean)                                                |
|  - Trailer: 8.58% (Median) | 8.87% (Mean)                                                         |
|  - Live Stream: 7.08% (Median) | 7.24% (Mean)                                                     |
|  - Interview: 6.66% (Median) | 6.73% (Mean)                                                       |
|  - Poll: 6.23% (Median) | 6.41% (Mean)                                                            |
+-----------------------------------------------------------+---------------------------------------+
| [Visual 2: 100% Stacked Bar Chart]                        | [Visual 3: Views vs Eng. Rate Scatter]|
| Interaction Mix by Platform                               | X: Total Views (Log Scale)            |
| - Instagram: 61% Likes, 17% Saves, 12% Shares, 10% Comm.  | Y: Engagement Rate %                  |
| - YouTube: 59% Likes, 17% Shares, 13% Comm., 11% Saves    | Legend: Content Type                  |
| - X: 52% Likes, 32% Shares (Reposts), 14% Comm., 3% Saves | Size: Total Interactions              |
+-----------------------------------------------------------+---------------------------------------+
```

---

## 4. Page 3: Timing & Publishing Optimizer

### Visual Layout & Configuration

```
+---------------------------------------------------------------------------------------------------+
|  [Visual 1: 7x24 Day of Week vs Hour Heatmap Matrix - Acceptance Criteria 2]                      |
|  Rows: Monday to Sunday | Columns: 0 to 23 Hours                                                  |
|  Values: Median Engagement Rate (Color scale: Dark Violet to Neon Cyan / Coral)                   |
|  - Top Specific Window: Sunday 10:00 (12.37% Median ER) & Sunday 16:00 (11.22% Median ER)         |
|  - Top Weekday Window: Tuesday 00:00 (12.24% Median ER) & Monday 05:00 (11.95% Median ER)         |
+-----------------------------------------------------------+---------------------------------------+
| [Visual 2: Day of Week Volume vs ER Combo]                | [Visual 3: Hour of Day Distribution]  |
| Best Overall Day: Wednesday (9.47% ER), Tuesday (9.39% ER)| Peak engagement hours: 00:00, 10:00,  |
| Peak Volume Days: Sunday (68.5M views), Thursday (72.3M)  | 03:00, 05:00, 16:00                   |
+---------------------------------------------------------------------------------------------------+
```
