# FanPulse: Data Quality & Governance Audit Report

**Author:** Lucky Sharma | **Role:** Data Analyst Assignment (HCL Tech)
**Audit Timestamp:** 2026-11-27 12:07:36

---

## 1. Executive Data Quality Overview

- **Raw Ingested Records:** 5,200
- **Unique Clean Active Posts (`posts_clean.csv`):** 4,994
- **Quarantined Deleted Posts (`deleted_posts.csv`):** 156
- **Viral Outliers Flagged (`outliers_flagged.csv`):** 388 (7.77% of active)
- **Zero-Views Posts (Rate set to NULL):** 120 (116 in active)

---

## 2. Issue-by-Issue Before & After Audit Log

| Issue Type | Description | Records Affected | Action Taken | Records Before | Records After |
|:---|:---|---:|:---|---:|---:|
| **Duplicates** | Duplicate post_id records and identical duplicate rows | 50 | Removed duplicate rows keeping first occurrence | 5200 | 5150 |
| **Text Inconsistency** | Inconsistent casing, trailing whitespace, and legacy aliases in platform | 4912 | Trimmed whitespace, standardized to canonical names ['YouTube', 'Instagram', 'X'], mapped 'Twitter' to 'X' | 5150 | 5150 |
| **Text Inconsistency** | Inconsistent casing, whitespace, and 'reels' aliases in content_type | 809 | Standardized to 8 canonical categories: Match Highlights, Reel/Short, Behind the Scenes, Interview, Live Stream, Meme, Poll, Trailer | 5150 | 5150 |
| **Missing Values** | Null or missing post titles | 49 | Imputed missing titles with placeholder '[Exclusive Untitled Post]' | 5150 | 5150 |
| **Missing Values** | Null values in followers_at_post count | 29 | Imputed with channel median follower benchmark (1,010,876) | 5150 | 5150 |
| **Missing Values** | Null values in post views metric | 41 | Treated as unpublished/failed upload: set views to 0 with NULL engagement rate | 5150 | 5150 |
| **Missing Values** | Null values across likes, comments, shares, or saves | 44 | Imputed missing interaction metrics with 0 | 5150 | 5150 |
| **Negative Counts** | Corrupted negative metric values in views and interaction counts | 51 | Normalized sign errors by converting negative integers to absolute values | 5150 | 5150 |
| **Inconsistent Counts** | Impossible metric condition where interactions exceeded total views | 43 | Re-scaled interaction counts proportionally to realistic ceiling (<= 35% of post views) | 5150 | 5150 |
| **Mixed Date Formats** | Mixed date timestamp formats (US slashes, EU dashes, ISO-T, 12-hr AM/PM) | 620 | Standardized all timestamps to ISO 8601 (YYYY-MM-DD HH:MM:SS) and extracted calendar features | 5150 | 5150 |
| **Deleted Posts** | Posts flagged as deleted due to takedowns, embargoes, or moderation | 156 | Quarantined into separate archival table 'deleted_posts.csv' and excluded from active KPI analysis | 5150 | 4994 |
| **Zero Views Handling** | Posts with zero views (unpublished / zero reach) | 120 | Assigned NULL (NaN) engagement rate to guard against division-by-zero; excluded from KPI averages | 5150 | 5150 |
| **Viral Outliers** | Viral outlier view spikes exceeding Tukey's IQR fence (Q3 + 1.5*IQR = 82,853 views) | 388 | Flagged in column 'is_viral_outlier' and exported to 'outliers_flagged.csv' for dual-baseline tracking | 4994 | 4994 |

---

## 3. Tukey's IQR Viral Outlier Detection Parameters

- **Q1 (25th percentile views):** 16,260
- **Q3 (75th percentile views):** 42,898
- **IQR (Q3 - Q1):** 26,637
- **Upper Threshold ($Q3 + 1.5 \times IQR$):** **82,853 views**
- **Total Posts Exceeding Threshold:** 388

---

## 4. Dual-Baseline KPI Scorecard

| Metric | With Viral Outliers (All Active) | Without Viral Outliers (Typical Baseline) | Viral Outliers Segment |
|:---|---:|---:|---:|
| **Post Count** | 4,878 | 4,490 | 388 |
| **Total Views** | 304,190,463 | 127,224,222 | 176,966,241 |
| **Total Interactions** | 31,404,102 | 13,065,097 | 18,339,005 |
| **Mean Views / Post** | 62,360 | 28,335 | 456,099 |
| **Mean Engagement Rate** | 10.2699% | 10.2665% | 10.3089% |
| **Median Engagement Rate** | 10.1133% | 10.1133% | 10.1135% |
