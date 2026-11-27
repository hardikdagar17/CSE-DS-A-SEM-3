# FanPulse: Power BI Data Model Architecture & Specification
**Author:** Lucky Sharma  
**Assignment:** HCL Tech Data Analyst Assignment  
**Domain:** Sports & Entertainment Social Media Engagement Analysis  

---

## 1. Architectural Overview & Modeling Philosophy

The FanPulse analytics data model follows a **Star Schema** optimized for high analytical throughput, sub-second visual rendering, and rigorous enforcement of business rules:
- **Active vs. Deleted Posts:** Deleted posts are separated into an isolated archival table (`Fact_Posts_Deleted`) and are *not* included in active KPI calculations.
- **Handling Zero Views:** Posts with zero views carry a `BLANK()` / `NULL` engagement rate and are mathematically excluded from average calculations using DAX `DIVIDE([Total Interactions], [Total Views], BLANK())`.
- **Viral Outlier Segmentation:** The fact table contains an explicit flag `Is_Viral_Outlier` (determined by IQR threshold: $Q3 + 1.5 \times IQR$ on views). Slicers and DAX measures dynamically toggle and benchmark KPIs *With* and *Without* viral outliers.
- **Content Ranking on Median:** To protect content ranking from single-event viral distortions, ranking measures strictly use `MEDIANX()`.

---

## 2. Table Specifications & Relationships

```
                     +------------------------+
                     |       Dim_Date         |
                     +------------------------+
                     | DateKey (PK)           |
                     | Date                   |
                     | Year                   |
                     | MonthName              |
                     | MonthNumber            |
                     | YearMonth              |
                     | DayOfWeekNumber (0-6)  |
                     | DayName                |
                     | IsWeekend              |
                     +-----------+------------+
                                 | 1
                                 |
                                 | *
+-----------------------+    +---+---------------------+    +-------------------------+
|     Dim_Platform      |    |    Fact_Posts_Active    |    |     Dim_ContentType     |
+-----------------------+    +-------------------------+    +-------------------------+
| PlatformID (PK)       | 1  | PostID (PK)             |  1 | ContentTypeID (PK)      |
| PlatformName          +----+ PlatformID (FK)         +----+ ContentTypeName         |
| PlatformIcon          | *  | ContentTypeID (FK)      |  * | ContentCategory         |
| PrimaryInteraction    |    | DateKey (FK)            |    | TargetAudience          |
+-----------------------+    | TimeHourKey (FK)        |    +-------------------------+
                             | Title                   |
                             | Hashtags                |
                             | Views                   |
                             | Likes                   |
                             | Comments                |
                             | Shares                  |
                             | Saves                   |
                             | FollowersAtPost         |
                             | TotalInteractions       |
                             | EngagementRate          |
                             | IsViralOutlier          |
                             +-----------+-------------+
                                         | *
                                         |
                                         | 1
                             +-----------+-------------+
                             |        Dim_Time         |
                             +-------------------------+
                             | TimeHourKey (PK)        |
                             | HourOfDay (0-23)        |
                             | HourRangeLabel          |
                             | DayPart                 |
                             +-------------------------+
```

### Supporting Tables (Out-of-Star Archival & Validation)
1. **`Fact_Posts_Deleted`** (Disconnected Table):
   - Stores the 170 quarantined deleted posts (`is_deleted = 1`).
   - Accessible on a dedicated Data Quality / Governance audit tab.
2. **`Verification_Sample_10`** (Reference Table):
   - Stores the 10 audited verification records comparing manual calculations against pipeline outputs.

---

## 3. Data Dictionary

| Table Name | Column Name | Data Type | Description |
|:---|:---|:---|:---|
| `Fact_Posts_Active` | `post_id` | String / Text | Unique identifier for each post (e.g., `FP_00001`). Primary key. |
| `Fact_Posts_Active` | `platform` | String / Text | Social media platform: `YouTube`, `Instagram`, `X`. |
| `Fact_Posts_Active` | `content_type` | String / Text | Format: `Match Highlights`, `Reel/Short`, `Behind the Scenes`, etc. |
| `Fact_Posts_Active` | `posted_at` | DateTime | Timestamp of publication. |
| `Fact_Posts_Active` | `views` | Integer | Total post views. Strictly $\ge 0$. |
| `Fact_Posts_Active` | `likes` | Integer | Total like interactions. |
| `Fact_Posts_Active` | `comments` | Integer | Total user comments. |
| `Fact_Posts_Active` | `shares` | Integer | Total shares / retweets / reposts. |
| `Fact_Posts_Active` | `saves` | Integer | Total bookmarks / saves. |
| `Fact_Posts_Active` | `followers_at_post` | Integer | Follower count at time of publication. |
| `Fact_Posts_Active` | `total_interactions` | Integer | Calculated column: `likes + comments + shares + saves`. |
| `Fact_Posts_Active` | `engagement_rate` | Decimal / Percentage | Pre-computed post-level rate: `total_interactions / views * 100`. `NULL` when views = 0. |
| `Fact_Posts_Active` | `is_viral_outlier` | Integer (0/1) | Flagged via IQR method ($Views > Q3 + 1.5 \times IQR$). |

---

## 4. Power Query (M Code) Transformation Recipes

```powerquery
let
    // 1. Ingest cleaned active posts
    Source = Csv.Document(File.Contents("data/processed/posts_active.csv"), [Delimiter=",", Columns=20, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers",{
        {"post_id", type text}, {"platform", type text}, {"content_type", type text},
        {"title", type text}, {"hashtags", type text}, {"posted_at", type datetime},
        {"posted_date", type date}, {"year_month", type text}, {"day_of_week", Int64.Type},
        {"day_name", type text}, {"hour_of_day", Int64.Type}, {"views", Int64.Type},
        {"likes", Int64.Type}, {"comments", Int64.Type}, {"shares", Int64.Type},
        {"saves", Int64.Type}, {"followers_at_post", Int64.Type}, {"is_deleted", Int64.Type},
        {"total_interactions", Int64.Type}, {"engagement_rate", type number},
        {"is_viral_outlier", Int64.Type}
    }),
    // 2. Replace 0-view error or empty rates with null
    #"Replaced Zero View Rates" = Table.ReplaceValue(#"Changed Type", each [engagement_rate], each if [views] = 0 then null else [engagement_rate], Replacer.ReplaceValue, {"engagement_rate"})
in
    #"Replaced Zero View Rates"
```
