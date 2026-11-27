# FanPulse: Power BI Executive Demo Narration Script
**Presenter:** Lucky Sharma | **Assignment:** HCL Tech Data Analyst  
**Project:** FanPulse Social Media Engagement Analysis (Sports & Entertainment Domain)  
**Total Target Video Duration:** 3:30 to 4:00 Minutes  
**Reference Video Recording:** `docs/demo/dashboard_demo.webm`  

---

## Script Overview & Presentation Outline

| Time Stamp | Section | Core Visual Focus | Narrative Objective |
|:---|:---|:---|:---|
| **0:00 – 0:35** | **1. Introduction & Executive Problem Context** | Title Banner & Top KPI Cards | Introduce project, scope (4,994 posts, 304M views), and the business challenge of viral distortion. |
| **0:35 – 1:15** | **2. Star Schema & Data Architecture** | Star Schema Model View | Explain the 1:N conformed dimensions, surrogate keys, and quarantined deleted posts. |
| **1:15 – 2:00** | **3. Executive KPI Dashboard & Outlier Toggle** | Page 1, Outlier Bookmark Buttons | Demonstrate dual-baseline scorecard: All Posts (304M views) vs Organic Baseline (127M views). |
| **2:00 – 2:45** | **4. Content Strategy & 3-Level Drill-Down** | Page 2, Bar Chart & Matrix Visual | Explain why ranking by MEDIAN ER (Reels #1 at 10.14%) protects editorial budget; demonstrate drill-down. |
| **2:45 – 3:15** | **5. Publishing Timing Optimizer & 7x24 Heatmap** | Page 3, Matrix Heatmap & Slots Bar | Highlight Sunday 00:00 and 19:00 peak windows ($N \ge 30$) and the Posting Slot Index. |
| **3:15 – 3:45** | **6. Strategic Business Recommendations & Wrap-Up** | Executive Summary Slide / Closing View | Deliver 3 strategic takeaways for leadership and conclude presentation. |

---

## Word-for-Word Narration Script with Visual Cues

### Section 1: Introduction & Executive Problem Context [0:00 – 0:35]
**[Visual Cue: Start on full screen view of Page 1 (Executive KPI & Outlier Intelligence). Cursor rests on the FanPulse brand banner.]**

> **Speaker (Lucky Sharma):**  
> *"Hello everyone. My name is Lucky Sharma, and today I am excited to present **FanPulse**, an end-to-end Social Media Engagement Analysis project engineered for a high-growth Sports and Entertainment digital publisher as part of my HCL Tech Data Analyst assignment.*  
>  
> *In sports and entertainment, occasional mega-viral moments—like an unscripted stoppage-time football goal or a blockbuster trailer drop—can generate millions of impressions overnight. But when media companies evaluate daily content performance using simple arithmetic averages, those rare spikes completely distort reality, leading to misguided creative budgets.*  
>  
> *FanPulse analyzes over 4,990 multi-platform posts across YouTube, Instagram, and X over a 12-month timeline, establishing strict data governance and ranking content using robust, median-based statistics."*

---

### Section 2: Star Schema & Data Architecture [0:35 – 1:15]
**[Visual Cue: Switch to Power BI Model View showing the clean Star Schema. Hover over Fact_Posts in the center and point out relationships to Dim_Platform, Dim_ContentType, Dim_Date, and Dim_Time.]**

> **Speaker (Lucky Sharma):**  
> *"Let’s examine the underlying data architecture. We designed a high-performance **Star Schema** centered around our fact table, `Fact_Posts`, linked via one-to-many single-directional relationships to four conformed dimensions: `Dim_Platform`, `Dim_ContentType`, `Dim_Date`, and `Dim_Time`.*  
>  
> *Notice our data governance rules: 156 deleted posts caused by copyright takedowns or licensing embargoes were quarantined into an isolated table, completely removing them from active KPIs. Furthermore, 120 zero-view posts were assigned a strict `NULL` engagement rate, preventing any division-by-zero errors in DAX and SQL.*  
>  
> *Every metric was cross-audited using automated pytest unit tests against hand-calculated samples with 100% precision."*

---

### Section 3: Executive KPI Dashboard & Outlier Toggle [1:15 – 2:00]
**[Visual Cue: Switch back to Page 1 of the report. Point out the 6 top KPI cards. Then click the 'Without Outliers' bookmark button, watch the cards dynamically recalculate, and click back to 'With Outliers'.]**

> **Speaker (Lucky Sharma):**  
> *"Looking at our Executive Scorecard, our active posts generated **304.2 million views** and **31.4 million interactions**, with a mean engagement rate of **10.27%** and a median rate of **10.12%**.*  
>  
> *Using Tukey’s Interquartile Range method on views, we flagged **388 viral outliers** that exceeded our statistical upper threshold of 82,853 views.*  
>  
> *Watch what happens when I click our interactive bookmark toggle for **'Without Outliers'**:*  
> *Instantly, our metrics filter down to our true organic baseline: **127.2 million views** across 4,490 typical posts, with an average view count of **28,335 views per post**.*  
>  
> *This single toggle proves our first major insight: **7.77% of posts generate 58.2% of all channel impressions**. By establishing dual-baseline reporting, leadership can evaluate sponsor reach without demoralizing editorial teams with inflated baseline targets."*

---

### Section 4: Content Strategy & 3-Level Drill-Down [2:00 – 2:45]
**[Visual Cue: Navigate to Page 2 (Content Strategy). Point to the horizontal bar chart showing Content Types ranked by Median ER. Then turn on Drill-Down on the Matrix visual, click 'Instagram', then click 'Reel/Short' to show individual posts.]**

> **Speaker (Lucky Sharma):**  
> *"Next, in our Content Strategy view, we addressed Acceptance Criteria 3: ranking content types on **Median Engagement Rate**.*  
>  
> *If we had used raw view counts, long-form Match Highlights and Trailers would appear to dominate. However, ranking by Median reveals that **Reels and Shorts rank Number 1** at **10.14% Median ER**, followed closely by **Trailers at 10.13%** and **Memes at 10.12%**.*  
>  
> *Now let's test our interactive 3-level drill-down hierarchy:*  
> *From the top level, I click into **Instagram**—which instantly breaks down Instagram's 137.5 million impressions into its 8 content types. Drilling one level further into **Reel/Short**, we see individual post titles, their exact interaction mix, and their engagement rate.*  
>  
> *This allows creative directors to analyze exactly which high-velocity clips drove audience retention."*

---

### Section 5: Publishing Timing Optimizer & 7x24 Heatmap [2:45 – 3:15]
**[Visual Cue: Navigate to Page 3 (Timing Optimizer). Hover over the peak cyan cells in the 7x24 Matrix visual on Sunday 00:00 and Sunday 19:00. Point to the Posting Slot Index chart.]**

> **Speaker (Lucky Sharma):**  
> *"On Page 3, we answer the vital question: **When should we publish?***  
>  
> *Rather than relying on small sample noise, we evaluated all day-and-hour slots with a statistically significant sample size of at least **30 posts per slot**.*  
>  
> *Our 7x24 matrix heatmap highlights our peak engagement windows in bright cyan:*  
> *- **Sunday midnight (00:00)** achieved our highest engagement at **10.75% Median ER** across 98 posts.*  
> *- **Sunday evening (19:00)** followed at **10.61% Median ER** across 77 posts.*  
> *- **Saturday noon (12:00)** reached **10.52% Median ER** across 110 posts.*  
>  
> *Overall, Sunday ranks as our top day with a **10.19% Median ER** and over 58.9 million impressions, confirming that leisure weekend hours drive the highest consumer focus for sports and entertainment."*

---

### Section 6: Strategic Recommendations & Conclusion [3:15 – 3:45]
**[Visual Cue: Return to executive overview or display summary slide with bullet points.]**

> **Speaker (Lucky Sharma):**  
> *"To conclude, based on this empirical data, we present three clear strategic recommendations for leadership:*  
>  
> *1. **Reallocate 30% of creative bandwidth** toward rapid-turnaround vertical video and culture-reactive memes released within 90 minutes of live sports events.*  
> *2. **Anchor tentpole releases**—such as exclusive player interviews and official trailers—to our validated peak windows: Saturday noon and Sunday evening.*  
> *3. **Align Call-to-Actions with platform DNA**: prioritize **Saves** on Instagram where bookmarking represents 13.2% of interactions, and prioritize **Shares** on X where reposts account for 16.3% of reach.*  
>  
> *Thank you very much for your time. This concludes the demonstration of FanPulse."*
