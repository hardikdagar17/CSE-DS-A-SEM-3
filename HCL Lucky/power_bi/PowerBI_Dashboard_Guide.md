# FanPulse: Complete Step-by-Step Power BI Dashboard Build Guide
**Author:** Lucky Sharma | **Assignment:** HCL Tech Data Analyst  
**Project:** FanPulse Social Media Engagement Analysis (Sports & Entertainment)  
**Target Output:** `FanPulse_Dashboard.pbix`  

---

## 1. Prerequisites & Source Files

All files required for this build are located in the local directory `power_bi/data/`:
1. `Fact_Posts.csv` (4,994 rows of cleaned active posts)
2. `Dim_Platform.csv` (3 platforms: Instagram, YouTube, X)
3. `Dim_ContentType.csv` (8 content formats and production tiers)
4. `Dim_Date.csv` (376 calendar days from Nov 2025 to Nov 2026)
5. `Dim_Time.csv` (24 hourly records with Day Part labels)

---

## 2. Phase 1: Data Ingestion & Power Query Transformations

### Step 1.1: Launch Power BI Desktop & Ingest CSVs
1. Open **Power BI Desktop**.
2. Click **Get Data** $\rightarrow$ select **Text/CSV** $\rightarrow$ click **Connect**.
3. Ingest each CSV one by one from `power_bi/data/`:
   - Select `Dim_Platform.csv` $\rightarrow$ click **Transform Data** (opens Power Query Editor).
   - In Power Query Editor, click **New Source** (top ribbon) $\rightarrow$ **Text/CSV** $\rightarrow$ select `Dim_ContentType.csv`.
   - Repeat for `Dim_Date.csv`, `Dim_Time.csv`, and `Fact_Posts.csv`.

### Step 1.2: Validate Data Types in Power Query
Select each query in the left panel and verify column data types:

- **`Dim_Platform`**:
  - `platform_id`: **Whole Number**
  - `platform_name`, `platform_category`, `primary_interaction`: **Text**
- **`Dim_ContentType`**:
  - `content_type_id`: **Whole Number**
  - `content_type_name`, `format_type`, `production_tier`: **Text**
- **`Dim_Time`**:
  - `time_hour_key`, `hour_of_day`: **Whole Number**
  - `day_part`, `time_band_label`: **Text**
- **`Dim_Date`**:
  - `date_key`, `calendar_year`, `calendar_quarter`, `month_num`, `day_of_month`, `day_of_week`, `is_weekend`: **Whole Number**
  - `full_date`: **Date**
  - `month_name`, `year_month`, `day_name`: **Text**
- **`Fact_Posts`**:
  - `post_id`, `title`, `hashtags`: **Text**
  - `platform_id`, `content_type_id`, `date_key`, `time_hour_key`: **Whole Number**
  - `posted_at`: **Date/Time**
  - `views`, `likes`, `comments`, `shares`, `saves`, `followers_at_post`, `total_interactions`: **Whole Number**
  - `engagement_rate`: **Decimal Number**
  - `is_viral_outlier`, `is_deleted`: **Whole Number**

### Step 1.3: Apply Zero Views Replacement Rule in Power Query
1. Select `Fact_Posts` query.
2. Select the `engagement_rate` column.
3. Click **Transform** ribbon $\rightarrow$ **Replace Values**:
   - *Value To Find:* leave blank or click custom condition:
   - In the formula bar, ensure the transformation handles zero views:
     `= Table.ReplaceValue(#"Changed Type", each [engagement_rate], each if [views] = 0 then null else [engagement_rate], Replacer.ReplaceValue, {"engagement_rate"})`
4. Click **Home** ribbon $\rightarrow$ **Close & Apply**.

---

## 3. Phase 2: Star Schema Relationships Setup

1. In Power BI Desktop, click the **Model View** icon (left navigation bar, 3rd icon).
2. Arrange the tables into a clean Star Schema with `Fact_Posts` in the center and the 4 dimensions surrounding it.
3. Drag and drop to create the following relationships:

| From Table (Dimension) | From Column (PK) | To Table (Fact) | To Column (FK) | Cardinality | Cross Filter Direction | Active |
|:---|:---|:---|:---|:---:|:---:|:---:|
| `Dim_Platform` | `platform_id` | `Fact_Posts` | `platform_id` | 1 to Many ($1:*$) | Single | Yes |
| `Dim_ContentType` | `content_type_id` | `Fact_Posts` | `content_type_id` | 1 to Many ($1:*$) | Single | Yes |
| `Dim_Date` | `date_key` | `Fact_Posts` | `date_key` | 1 to Many ($1:*$) | Single | Yes |
| `Dim_Time` | `time_hour_key` | `Fact_Posts` | `time_hour_key` | 1 to Many ($1:*$) | Single | Yes |

4. **Sort Columns by Attribute:**
   - In `Dim_Date`, select `month_name` $\rightarrow$ click **Column Tools** ribbon $\rightarrow$ **Sort by Column** $\rightarrow$ select `month_num`.
   - In `Dim_Date`, select `day_name` $\rightarrow$ **Sort by Column** $\rightarrow$ select `day_of_week`.
   - In `Dim_Time`, select `time_band_label` $\rightarrow$ **Sort by Column** $\rightarrow$ select `hour_of_day`.

---

## 4. Phase 3: Create DAX Measures Table

1. On the **Home** ribbon, click **Enter Data**.
2. Name the table `_Measures` and click **Load**.
3. Create each DAX measure from `power_bi/dax_measures.dax` by right-clicking `_Measures` $\rightarrow$ **New Measure**:
   - `[Total Posts]`
   - `[Total Views]`
   - `[Total Interactions]`
   - `[Mean Engagement Rate %]`
   - `[Median Engagement Rate %]`
   - `[Content Rank by Median ER]`
   - `[Viral Outliers Count]`
   - `[Views Outlier Contribution %]`
   - `[% Likes]`, `[% Comments]`, `[% Shares]`, `[% Saves]`
   - `[Follower-Adjusted ER %]`
   - `[Posting Slot Index]`
4. Format each rate measure as **Percentage** with **2 decimal places** in the **Measure Tools** ribbon.

---

## 5. Phase 4: Canvas Layout & Visuals Creation

### Page 1: Executive KPI & Outlier Intelligence

1. **Canvas Formatting:**
   - Click canvas background $\rightarrow$ **Format page** $\rightarrow$ **Canvas background**:
   - Color: `#0B0F19`, Transparency: `0%`.
2. **Top Header / Title:**
   - Insert a Text Box: `FanPulse Social Media Intelligence | Sports & Entertainment Domain`.
   - Font: Segoe UI Bold 20pt, Color: `#00F2FE`. Subtext: `Author: Lucky Sharma | HCL Tech Assignment`.
3. **Top Slicers:**
   - **Platform Slicer:** Insert a Slicer visual $\rightarrow$ Field: `Dim_Platform[platform_name]`. Format $\rightarrow$ Slicer Settings $\rightarrow$ Style: **Tile** (Horizontal buttons).
   - **Date Range Slicer:** Insert a Slicer visual $\rightarrow$ Field: `Dim_Date[full_date]`. Format $\rightarrow$ Style: **Between** (Date Slider).
4. **KPI Cards (Grid of 6 Cards across top):**
   - *Card 1 (Total Posts):* Field: `[Total Posts]`. Callout value font: 24pt `#F8FAFC`.
   - *Card 2 (Total Views):* Field: `[Total Views]`. Display units: Millions (`304.2M`).
   - *Card 3 (Total Interactions):* Field: `[Total Interactions]`. Display units: Millions (`31.4M`).
   - *Card 4 (Mean Engagement Rate):* Field: `[Mean Engagement Rate %]`. Color: `#00F2FE`.
   - *Card 5 (Median Engagement Rate):* Field: `[Median Engagement Rate %]`. Color: `#10B981`.
   - *Card 6 (Viral Outlier Count):* Field: `[Viral Outliers Count]`. Color: `#F43F5E`.
5. **Visual 1 (12-Month Views & Engagement Rate Trend):**
   - Insert **Line and Clustered Column Chart**:
     - *X-axis:* `Dim_Date[year_month]`.
     - *Column y-axis:* `[Total Views]`.
     - *Line y-axis:* `[Mean Engagement Rate %]`.
     - Column Color: `#38BDF8`, Line Color: `#00F2FE`.
6. **Visual 2 (Platform Interaction Composition - 100% Stacked Bar):**
   - Insert **100% Stacked Bar Chart**:
     - *Y-axis:* `Dim_Platform[platform_name]`.
     - *X-axis:* `Fact_Posts[likes]`, `Fact_Posts[comments]`, `Fact_Posts[shares]`, `Fact_Posts[saves]`.
     - Colors: Likes (`#38BDF8`), Comments (`#10B981`), Shares (`#F59E0B`), Saves (`#8B5CF6`).

---

### Page 2: Content Strategy & 3-Level Drill-Down

1. **Visual 1 (Content Type Ranking on Median ER - Core Acceptance Criteria 3):**
   - Insert **Clustered Bar Chart**:
     - *Y-axis:* `Dim_ContentType[content_type_name]`.
     - *X-axis:* `[Median Engagement Rate %]`.
     - Sort: Sort by `[Median Engagement Rate %]` Descending.
     - Bar color: `#00F2FE`. Data labels: On (`10.14%`, `10.13%`, etc.).
2. **Visual 2 (Interactive Drill-Down Hierarchy: Platform $\rightarrow$ Content Type $\rightarrow$ Post):**
   - Insert a **Matrix visual** or **Clustered Bar Chart**:
     - In the *Rows / Y-axis* field well, add columns in exact hierarchical order:
       1. `Dim_Platform[platform_name]`
       2. `Dim_ContentType[content_type_name]`
       3. `Fact_Posts[title]`
     - In *Values / X-axis*: `[Total Posts]`, `[Total Views]`, `[Median Engagement Rate %]`, `[Follower-Adjusted ER %]`.
   - *How to use Drill-Down:*
     - Turn on **Click to turn on Drill down** (downward pitchfork arrow icon on visual header).
     - Clicking "Instagram" drills into Instagram's 8 Content Types.
     - Clicking "Reel/Short" drills into the individual video posts.
3. **Visual 3 (Top 10 Posts Table):**
   - Insert a **Table visual**:
     - Fields: `Fact_Posts[post_id]`, `Dim_Platform[platform_name]`, `Dim_ContentType[content_type_name]`, `Fact_Posts[title]`, `Fact_Posts[views]`, `Fact_Posts[total_interactions]`, `[Mean Engagement Rate %]`, `Fact_Posts[is_viral_outlier]`.
     - Sort by `[Mean Engagement Rate %]` Descending. Add top 10 visual filter.

---

### Page 3: Timing Optimizer & 7x24 Heatmap Matrix

1. **Visual 1 (Day-by-Hour 7x24 Matrix Heatmap - Acceptance Criteria 2):**
   - Insert a **Matrix visual**:
     - *Rows:* `Dim_Date[day_name]`.
     - *Columns:* `Dim_Time[hour_of_day]`.
     - *Values:* `[Median Engagement Rate %]`.
   - *Conditional Formatting (Heatmap Effect):*
     - In Visual Formatting $\rightarrow$ **Cell elements** $\rightarrow$ enable **Background color** for `[Median Engagement Rate %]`.
     - Format style: **Gradient**.
     - Minimum: `#0F172A` (Low ER, 8%).
     - Center: `#1E3A8A` (Mid ER, 10%).
     - Maximum: `#00F2FE` (Peak ER, 12.5%).
2. **Visual 2 (Marginal Best Day of Week):**
   - Insert **Column Chart**:
     - *X-axis:* `Dim_Date[day_name]`.
     - *Y-axis:* `[Median Engagement Rate %]`.
     - Sunday highlights as peak day (**10.19% Median ER**).
3. **Visual 3 (Posting Slot Index):**
   - Insert **Clustered Bar Chart**:
     - *Y-axis:* Combined Slot Label (`Day_Name & " at " & Hour`).
     - *X-axis:* `[Posting Slot Index]`.
     - Reference Line: Add constant line at `100` (Channel Average).

---

## 6. Phase 5: Setting Up Bookmarks for Viral Outlier Toggle

1. In Power BI, open **View** ribbon $\rightarrow$ check **Bookmarks** and **Selection** panes.
2. **State A: "With Viral Outliers" (Default View):**
   - In the Filters pane $\rightarrow$ ensure `Fact_Posts[is_viral_outlier]` is set to `(All)`.
   - In Bookmarks pane $\rightarrow$ click **Add** $\rightarrow$ rename to `BM_With_Outliers`.
3. **State B: "Without Viral Outliers" (Organic Baseline):**
   - In the Filters pane $\rightarrow$ set `Fact_Posts[is_viral_outlier] = 0`.
   - In Bookmarks pane $\rightarrow$ click **Add** $\rightarrow$ rename to `BM_Without_Outliers`.
4. **Create Interactive Toggle Buttons:**
   - Click **Insert** ribbon $\rightarrow$ **Buttons** $\rightarrow$ **Blank**.
   - Button 1: Text `With Outliers`. Format $\rightarrow$ **Action**: Type = **Bookmark**, Bookmark = `BM_With_Outliers`.
   - Button 2: Text `Without Outliers`. Format $\rightarrow$ **Action**: Type = **Bookmark**, Bookmark = `BM_Without_Outliers`.
5. Test the buttons by Ctrl+clicking each: all KPI cards, bar charts, and trends dynamically recalculate to the organic baseline without viral distortion!

---

## 7. Quality Assurance Checklist

- [x] Star schema is purely $1:*$ single directional relationships with zero ambiguity.
- [x] Zero-view posts do not produce `#DIV/0!` errors (`BLANK()` returned).
- [x] Content ranking uses `[Median Engagement Rate %]` to guard against single viral distortions.
- [x] Drill-down functions seamlessly: Platform $\rightarrow$ Content Type $\rightarrow$ Post.
- [x] Bookmark buttons toggle cleanly between All Posts (304.2M views) and Baseline Posts (127.2M views).
