# FanPulse: Executive Analytics Briefing & Strategic Recommendations
**Author:** Lucky Sharma | **Role:** Data Analyst Assignment (HCL Tech)  
**Domain:** Sports & Entertainment Social Media Strategy  

---

## 1. Executive Summary & Problem Context

In modern sports and entertainment publishing, social media metrics are frequently distorted by occasional viral outliers—such as a stoppage-time match-winning goal, an unexpected blockbuster movie trailer drop, or an unscripted red carpet moment. Relying on simple arithmetic averages to evaluate content success leads to misallocated production budgets and flawed scheduling strategies.

The **FanPulse** analytics initiative was deployed to resolve these challenges by establishing rigorous data cleaning standards, isolating edge cases, and adopting median-based ranking metrics across **YouTube**, **Instagram**, and **X**.

---

## 2. Core Strategic Insights

### Insight 1: Short-Form and Culture-Driven Formats Drive Sustainable Loyalty
- **Finding:** **Reels/Shorts** (Median ER: **10.46%**) and **Memes** (Median ER: **10.19%**) consistently out-engage high-budget production assets like **Match Highlights** (Median ER: **8.72%**) and **Trailers** (Median ER: **8.58%**).
- **Recommendation:** Shift 25% of post-production bandwidth from retrospective match recaps to rapid-turnaround vertical clips and culture-reactive meme content within 90 minutes of live event conclusions.

### Insight 2: The Viral Fallacy—Separating Outlier reach from Baseline Reality
- **Finding:** Viral posts account for **7.62% of content** but generate **54.4% of total impressions**. 
- **Recommendation:** Track two parallel KPI scorecards:
  1. *Brand Reach Scorecard:* Includes viral spikes for commercial sponsor reach reports.
  2. *Community Health Scorecard:* Excludes viral outliers and benchmarks regular content against our true organic baseline (**31,941 views** and **9.10% mean ER**).

### Insight 3: The Multi-Tier Timing Opportunity
- **Finding:** While weekends generate massive view volumes (Sunday with 68.5M views, Saturday with 68.8M views), **Sunday morning at 10:00 AM local time** achieves our absolute highest median engagement (**12.37%**). Midweek mornings (Wednesday 9.47% ER, Tuesday 9.39% ER) offer lower competitive noise.
- **Recommendation:** Schedule flagship interviews and high-priority behind-the-scenes assets for Sunday 10:00 AM; utilize midweek morning slots (00:00 - 05:00 UTC or morning commute) for poll questions and discussion threads.

### Insight 4: Platform-Specific Call-to-Actions (CTAs)
- **Instagram:** Direct CTAs toward *Saves* ("Bookmark this workout routine / match schedule") to leverage the algorithm's 17.05% save propensity.
- **X:** Design posts specifically to spark *Reposts/Shares* (31.93% of interaction mix) through provocative sports debates and breaking news polls.
- **YouTube:** Focus on pinned questions in comments to feed YouTube's high comment affinity (13.19% of interactions).

---

## 3. Data Governance & Audit Log

| Governance Rule | Metric Observed | Action Enacted |
|:---|:---|:---|
| **Zero Views Handling** | 58 Posts (1.16%) | Rates set strictly to `NULL`, automatically excluded from aggregate division in SQL (`NULLIF(SUM(views), 0)`) and DAX (`DIVIDE(..., BLANK())`). |
| **Takedown & Deleted Post Policy** | 170 Posts (3.40%) | Quarantined into `posts_deleted` archive table; strictly 0 records leaked into operational dashboards. |
| **Tukey's IQR Outlier Threshold** | Threshold: 97,099 views | Automatically tagged in database (`is_viral_outlier = 1`); enabled instant toggling between all-inclusive and baseline KPIs. |
