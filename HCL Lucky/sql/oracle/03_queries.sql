-- ====================================================================
-- FanPulse: Social Media Engagement Analysis (Sports & Entertainment)
-- Author: Lucky Sharma | Assignment: HCL Tech Data Analyst
-- File: sql/oracle/03_queries.sql
-- Description: 10 Advanced Analytical Queries in Oracle SQL
--              Utilizes CTEs, Window Functions (ROW_NUMBER, DENSE_RANK,
--              LAG, PERCENTILE_CONT, RATIO_TO_REPORT).
-- ====================================================================

-- ====================================================================
-- QUERY 1: Post-Level Engagement Rate with Within-Platform Rank
-- Demonstrates: CASE statement zero-views guard, ROW_NUMBER() window function
-- ====================================================================
SELECT 
    p.post_id,
    pl.platform_name,
    ct.content_type_name,
    p.posted_at,
    p.views,
    p.total_interactions,
    CASE 
        WHEN p.views = 0 THEN NULL
        ELSE ROUND(((p.likes + p.comments + p.shares + p.saves) * 100.0) / p.views, 4)
    END AS computed_engagement_rate_pct,
    p.is_viral_outlier,
    ROW_NUMBER() OVER (
        PARTITION BY p.platform_id 
        ORDER BY p.engagement_rate DESC NULLS LAST
    ) AS rank_within_platform
FROM FACT_POSTS p
JOIN DIM_PLATFORM pl ON pl.platform_id = p.platform_id
JOIN DIM_CONTENT_TYPE ct ON ct.content_type_id = p.content_type_id
WHERE p.is_deleted = 0
FETCH FIRST 20 ROWS ONLY;

-- ====================================================================
-- QUERY 2: Platform Engagement Performance & Interaction Mix Deconstruction
-- Demonstrates: Multi-metric aggregations, RATIO_TO_REPORT / percentage shares
-- ====================================================================
SELECT 
    pl.platform_name,
    COUNT(*) AS total_posts,
    SUM(p.views) AS total_views,
    ROUND(AVG(p.views), 0) AS avg_views_per_post,
    SUM(p.total_interactions) AS total_interactions,
    ROUND(AVG(p.engagement_rate), 4) AS mean_engagement_rate_pct,
    ROUND(SUM(p.total_interactions) * 100.0 / NULLIF(SUM(p.views), 0), 4) AS aggregate_engagement_rate_pct,
    -- Interaction mix shares
    ROUND(SUM(p.likes) * 100.0 / NULLIF(SUM(p.total_interactions), 0), 2) AS pct_likes,
    ROUND(SUM(p.comments) * 100.0 / NULLIF(SUM(p.total_interactions), 0), 2) AS pct_comments,
    ROUND(SUM(p.shares) * 100.0 / NULLIF(SUM(p.total_interactions), 0), 2) AS pct_shares,
    ROUND(SUM(p.saves) * 100.0 / NULLIF(SUM(p.total_interactions), 0), 2) AS pct_saves,
    SUM(p.is_viral_outlier) AS viral_outliers_count
FROM FACT_POSTS p
JOIN DIM_PLATFORM pl ON pl.platform_id = p.platform_id
WHERE p.views > 0
GROUP BY pl.platform_name
ORDER BY mean_engagement_rate_pct DESC;

-- ====================================================================
-- QUERY 3: Content Type Ranking by MEDIAN Engagement Rate (Acceptance Criteria 3)
-- Demonstrates: PERCENTILE_CONT(0.5) WITHIN GROUP, DENSE_RANK() window function
-- Prevents a single mega-viral post from distorting strategic ranking.
-- ====================================================================
SELECT 
    DENSE_RANK() OVER (ORDER BY PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY p.engagement_rate) DESC) AS rank_by_median,
    ct.content_type_name,
    COUNT(*) AS post_count,
    SUM(p.views) AS total_views,
    ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY p.views), 0) AS median_views,
    ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY p.engagement_rate), 4) AS median_engagement_rate_pct,
    ROUND(AVG(p.engagement_rate), 4) AS mean_engagement_rate_pct,
    ROUND(STDDEV(p.engagement_rate), 4) AS stddev_engagement_rate,
    -- Interquartile Range on Engagement Rate
    ROUND(PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY p.engagement_rate) - 
          PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY p.engagement_rate), 4) AS iqr_engagement_rate
FROM FACT_POSTS p
JOIN DIM_CONTENT_TYPE ct ON ct.content_type_id = p.content_type_id
WHERE p.views > 0
GROUP BY ct.content_type_name
ORDER BY rank_by_median ASC;

-- ====================================================================
-- QUERY 4: Best Posting Slot (Day of Week + Hour) with Minimum Sample Size >= 30
-- Demonstrates: CTE, PERCENTILE_CONT(0.5), RANK() window function, Sample Threshold
-- ====================================================================
WITH slot_stats AS (
    SELECT 
        d.day_name,
        d.day_of_week,
        t.hour_of_day,
        t.day_part,
        COUNT(*) AS post_count,
        SUM(p.views) AS total_views,
        SUM(p.total_interactions) AS total_interactions,
        ROUND(AVG(p.views), 0) AS avg_views,
        ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY p.engagement_rate), 4) AS median_er_pct,
        ROUND(AVG(p.engagement_rate), 4) AS mean_er_pct
    FROM FACT_POSTS p
    JOIN DIM_DATE d ON d.date_key = p.date_key
    JOIN DIM_TIME t ON t.time_hour_key = p.time_hour_key
    WHERE p.views > 0
    GROUP BY d.day_name, d.day_of_week, t.hour_of_day, t.day_part
    HAVING COUNT(*) >= 30 -- Strict statistical confidence threshold
)
SELECT 
    RANK() OVER (ORDER BY median_er_pct DESC) AS slot_rank,
    day_name,
    hour_of_day,
    day_part,
    post_count,
    total_views,
    avg_views,
    median_er_pct,
    mean_er_pct
FROM slot_stats
ORDER BY slot_rank ASC
FETCH FIRST 10 ROWS ONLY;

-- ====================================================================
-- QUERY 5: Marginal Best Day of Week & Best Hour of Day
-- Demonstrates: Multi-level marginal performance CTEs
-- ====================================================================
WITH day_perf AS (
    SELECT 
        d.day_name,
        d.day_of_week,
        COUNT(*) AS total_posts,
        SUM(p.views) AS total_views,
        ROUND(AVG(p.views), 0) AS avg_views,
        ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY p.engagement_rate), 4) AS median_er_pct,
        ROUND(AVG(p.engagement_rate), 4) AS mean_er_pct,
        RANK() OVER (ORDER BY PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY p.engagement_rate) DESC) AS day_rank
    FROM FACT_POSTS p
    JOIN DIM_DATE d ON d.date_key = p.date_key
    WHERE p.views > 0
    GROUP BY d.day_name, d.day_of_week
)
SELECT day_rank, day_name, total_posts, total_views, avg_views, median_er_pct, mean_er_pct
FROM day_perf
ORDER BY day_rank ASC;

-- ====================================================================
-- QUERY 6: Top 10 Best Performing Posts Overall
-- Demonstrates: DENSE_RANK() OVER (ORDER BY engagement_rate DESC NULLS LAST)
-- ====================================================================
SELECT 
    DENSE_RANK() OVER (ORDER BY p.engagement_rate DESC NULLS LAST) AS overall_rank,
    p.post_id,
    pl.platform_name,
    ct.content_type_name,
    p.title,
    p.views,
    p.total_interactions,
    p.likes,
    p.comments,
    p.shares,
    p.saves,
    p.engagement_rate AS engagement_rate_pct,
    p.is_viral_outlier
FROM FACT_POSTS p
JOIN DIM_PLATFORM pl ON pl.platform_id = p.platform_id
JOIN DIM_CONTENT_TYPE ct ON ct.content_type_id = p.content_type_id
WHERE p.views > 0
ORDER BY overall_rank ASC
FETCH FIRST 10 ROWS ONLY;

-- ====================================================================
-- QUERY 7: Month-over-Month (MoM) Growth Analysis
-- Demonstrates: LAG() analytic window function, MoM growth calculations
-- ====================================================================
WITH monthly_metrics AS (
    SELECT 
        d.year_month,
        COUNT(*) AS monthly_posts,
        SUM(p.views) AS monthly_views,
        SUM(p.total_interactions) AS monthly_interactions,
        ROUND(AVG(p.engagement_rate), 4) AS monthly_avg_er
    FROM FACT_POSTS p
    JOIN DIM_DATE d ON d.date_key = p.date_key
    WHERE p.views > 0
    GROUP BY d.year_month
),
mom_lagged AS (
    SELECT 
        year_month,
        monthly_posts,
        monthly_views,
        LAG(monthly_views, 1) OVER (ORDER BY year_month) AS prev_month_views,
        monthly_interactions,
        LAG(monthly_interactions, 1) OVER (ORDER BY year_month) AS prev_month_interactions,
        monthly_avg_er,
        LAG(monthly_avg_er, 1) OVER (ORDER BY year_month) AS prev_month_avg_er
    FROM monthly_metrics
)
SELECT 
    year_month,
    monthly_posts,
    monthly_views,
    ROUND(((monthly_views - prev_month_views) * 100.0) / NULLIF(prev_month_views, 0), 2) AS views_mom_growth_pct,
    monthly_interactions,
    ROUND(((monthly_interactions - prev_month_interactions) * 100.0) / NULLIF(prev_month_interactions, 0), 2) AS interactions_mom_growth_pct,
    monthly_avg_er,
    ROUND(monthly_avg_er - prev_month_avg_er, 4) AS er_basis_point_change
FROM mom_lagged
ORDER BY year_month ASC;

-- ====================================================================
-- QUERY 8: Viral Outlier Detection via Tukey's IQR Method in SQL
-- Demonstrates: PERCENTILE_CONT(0.25) and (0.75) CTE to dynamically compute
--               upper threshold and compare KPIs With vs Without outliers.
-- ====================================================================
WITH iqr_bounds AS (
    SELECT 
        PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY views) AS q1,
        PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY views) AS q3,
        (PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY views) - 
         PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY views)) AS iqr,
        (PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY views) + 
         1.5 * (PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY views) - 
                PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY views))) AS upper_outlier_threshold
    FROM FACT_POSTS
    WHERE views > 0
),
tagged_posts AS (
    SELECT 
        p.*,
        b.upper_outlier_threshold,
        CASE WHEN p.views > b.upper_outlier_threshold THEN 1 ELSE 0 END AS dynamic_outlier_flag
    FROM FACT_POSTS p
    CROSS JOIN iqr_bounds b
    WHERE p.views > 0
)
SELECT 
    CASE WHEN dynamic_outlier_flag = 1 THEN 'Viral Outliers' ELSE 'Regular Baseline' END AS post_segment,
    COUNT(*) AS post_count,
    SUM(views) AS total_views,
    SUM(total_interactions) AS total_interactions,
    ROUND(AVG(views), 0) AS avg_views,
    ROUND(AVG(engagement_rate), 4) AS mean_engagement_rate_pct,
    ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY engagement_rate), 4) AS median_engagement_rate_pct
FROM tagged_posts
GROUP BY dynamic_outlier_flag
ORDER BY dynamic_outlier_flag DESC;

-- ====================================================================
-- QUERY 9: Follower-Adjusted Engagement Rate (Impact per 10,000 Followers)
-- Demonstrates: Normalization against audience size to evaluate brand resonance
-- ====================================================================
SELECT 
    ct.content_type_name,
    COUNT(*) AS post_count,
    ROUND(AVG(p.followers_at_post), 0) AS avg_followers,
    ROUND(AVG(p.views), 0) AS avg_views,
    -- Standard Engagement Rate (interactions / views)
    ROUND(AVG(p.engagement_rate), 4) AS standard_er_pct,
    -- Follower-Adjusted Engagement Rate: interactions / followers * 100
    ROUND(AVG((p.total_interactions * 100.0) / NULLIF(p.followers_at_post, 0)), 4) AS follower_er_pct,
    -- Account Reach Efficiency: views / followers * 100
    ROUND(AVG((p.views * 100.0) / NULLIF(p.followers_at_post, 0)), 2) AS audience_reach_ratio_pct
FROM FACT_POSTS p
JOIN DIM_CONTENT_TYPE ct ON ct.content_type_id = p.content_type_id
WHERE p.views > 0
GROUP BY ct.content_type_name
ORDER BY follower_er_pct DESC;

-- ====================================================================
-- QUERY 10: Posting Slot Performance Index (Relative to Overall Mean)
-- Demonstrates: Index score where 100 = Channel Average Performance
-- ====================================================================
WITH overall_benchmark AS (
    SELECT AVG(engagement_rate) AS benchmark_mean_er
    FROM FACT_POSTS
    WHERE views > 0
),
slot_performance AS (
    SELECT 
        d.day_name,
        t.hour_of_day,
        COUNT(*) AS post_count,
        ROUND(AVG(p.engagement_rate), 4) AS slot_mean_er
    FROM FACT_POSTS p
    JOIN DIM_DATE d ON d.date_key = p.date_key
    JOIN DIM_TIME t ON t.time_hour_key = p.time_hour_key
    WHERE p.views > 0
    GROUP BY d.day_name, t.hour_of_day
    HAVING COUNT(*) >= 30
)
SELECT 
    s.day_name,
    s.hour_of_day,
    s.post_count,
    s.slot_mean_er,
    ROUND(b.benchmark_mean_er, 4) AS overall_benchmark_er,
    -- Index > 100 indicates above-average slot
    ROUND((s.slot_mean_er / b.benchmark_mean_er) * 100, 2) AS posting_slot_index
FROM slot_performance s
CROSS JOIN overall_benchmark b
ORDER BY posting_slot_index DESC
FETCH FIRST 10 ROWS ONLY;
