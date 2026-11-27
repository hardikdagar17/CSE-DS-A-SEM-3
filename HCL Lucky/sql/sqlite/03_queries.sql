-- ====================================================================
-- FanPulse: Social Media Engagement Analysis (Sports & Entertainment)
-- Author: Lucky Sharma | Assignment: HCL Tech Data Analyst
-- File: sql/sqlite/03_queries.sql
-- Description: 10 Analytical Queries (SQLite Compatible)
-- ====================================================================

-- Query 1: Post-Level Engagement Rate with Within-Platform Rank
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
        ORDER BY p.engagement_rate DESC
    ) AS rank_within_platform
FROM fact_posts p
JOIN dim_platform pl ON pl.platform_id = p.platform_id
JOIN dim_content_type ct ON ct.content_type_id = p.content_type_id
WHERE p.is_deleted = 0
LIMIT 20;

-- Query 2: Platform Engagement Performance & Mix Breakdown
SELECT 
    pl.platform_name,
    COUNT(*) AS total_posts,
    SUM(p.views) AS total_views,
    ROUND(AVG(p.views), 0) AS avg_views_per_post,
    SUM(p.total_interactions) AS total_interactions,
    ROUND(AVG(p.engagement_rate), 4) AS mean_engagement_rate_pct,
    ROUND((SUM(p.total_interactions) * 100.0) / SUM(p.views), 4) AS aggregate_engagement_rate_pct,
    ROUND((SUM(p.likes) * 100.0) / SUM(p.total_interactions), 2) AS pct_likes,
    ROUND((SUM(p.comments) * 100.0) / SUM(p.total_interactions), 2) AS pct_comments,
    ROUND((SUM(p.shares) * 100.0) / SUM(p.total_interactions), 2) AS pct_shares,
    ROUND((SUM(p.saves) * 100.0) / SUM(p.total_interactions), 2) AS pct_saves,
    SUM(p.is_viral_outlier) AS viral_outliers_count
FROM fact_posts p
JOIN dim_platform pl ON pl.platform_id = p.platform_id
WHERE p.views > 0
GROUP BY pl.platform_name
ORDER BY mean_engagement_rate_pct DESC;

-- Query 3: Content Type Performance Breakdown
SELECT 
    ct.content_type_name,
    COUNT(*) AS post_count,
    SUM(p.views) AS total_views,
    ROUND(AVG(p.views), 0) AS avg_views,
    SUM(p.total_interactions) AS total_interactions,
    ROUND(AVG(p.engagement_rate), 4) AS mean_engagement_rate_pct,
    DENSE_RANK() OVER (ORDER BY AVG(p.engagement_rate) DESC) AS rank_by_mean
FROM fact_posts p
JOIN dim_content_type ct ON ct.content_type_id = p.content_type_id
WHERE p.views > 0
GROUP BY ct.content_type_name
ORDER BY mean_engagement_rate_pct DESC;

-- Query 4: Best Posting Slot (Day of Week + Hour) with Sample Size >= 30
WITH slot_stats AS (
    SELECT 
        d.day_name,
        d.day_of_week,
        t.hour_of_day,
        t.day_part,
        COUNT(*) AS post_count,
        SUM(p.views) AS total_views,
        ROUND(AVG(p.views), 0) AS avg_views,
        ROUND(AVG(p.engagement_rate), 4) AS mean_er_pct
    FROM fact_posts p
    JOIN dim_date d ON d.date_key = p.date_key
    JOIN dim_time t ON t.time_hour_key = p.time_hour_key
    WHERE p.views > 0
    GROUP BY d.day_name, d.day_of_week, t.hour_of_day, t.day_part
    HAVING COUNT(*) >= 30
)
SELECT 
    RANK() OVER (ORDER BY mean_er_pct DESC) AS slot_rank,
    day_name,
    hour_of_day,
    day_part,
    post_count,
    total_views,
    avg_views,
    mean_er_pct
FROM slot_stats
ORDER BY slot_rank ASC
LIMIT 10;

-- Query 5: Marginal Best Day of Week
SELECT 
    d.day_name,
    d.day_of_week,
    COUNT(*) AS total_posts,
    SUM(p.views) AS total_views,
    ROUND(AVG(p.views), 0) AS avg_views,
    ROUND(AVG(p.engagement_rate), 4) AS mean_er_pct,
    DENSE_RANK() OVER (ORDER BY AVG(p.engagement_rate) DESC) AS day_rank
FROM fact_posts p
JOIN dim_date d ON d.date_key = p.date_key
WHERE p.views > 0
GROUP BY d.day_name, d.day_of_week
ORDER BY day_rank ASC;

-- Query 6: Top 10 Posts Overall
SELECT 
    DENSE_RANK() OVER (ORDER BY p.engagement_rate DESC) AS overall_rank,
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
FROM fact_posts p
JOIN dim_platform pl ON pl.platform_id = p.platform_id
JOIN dim_content_type ct ON ct.content_type_id = p.content_type_id
WHERE p.views > 0
ORDER BY overall_rank ASC
LIMIT 10;

-- Query 7: Month-over-Month (MoM) Growth Analysis
WITH monthly_metrics AS (
    SELECT 
        d.year_month,
        COUNT(*) AS monthly_posts,
        SUM(p.views) AS monthly_views,
        SUM(p.total_interactions) AS monthly_interactions,
        ROUND(AVG(p.engagement_rate), 4) AS monthly_avg_er
    FROM fact_posts p
    JOIN dim_date d ON d.date_key = p.date_key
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

-- Query 8: Viral Outlier Impact Summary
SELECT 
    CASE WHEN is_viral_outlier = 1 THEN 'Viral Outliers' ELSE 'Regular Baseline' END AS post_segment,
    COUNT(*) AS post_count,
    SUM(views) AS total_views,
    SUM(total_interactions) AS total_interactions,
    ROUND(AVG(views), 0) AS avg_views,
    ROUND(AVG(engagement_rate), 4) AS mean_engagement_rate_pct
FROM fact_posts
WHERE views > 0
GROUP BY is_viral_outlier
ORDER BY is_viral_outlier DESC;

-- Query 9: Follower-Adjusted Engagement Rate
SELECT 
    ct.content_type_name,
    COUNT(*) AS post_count,
    ROUND(AVG(p.followers_at_post), 0) AS avg_followers,
    ROUND(AVG(p.views), 0) AS avg_views,
    ROUND(AVG(p.engagement_rate), 4) AS standard_er_pct,
    ROUND(AVG((p.total_interactions * 100.0) / NULLIF(p.followers_at_post, 0)), 4) AS follower_er_pct,
    ROUND(AVG((p.views * 100.0) / NULLIF(p.followers_at_post, 0)), 2) AS reach_per_follower_pct
FROM fact_posts p
JOIN dim_content_type ct ON ct.content_type_id = p.content_type_id
WHERE p.views > 0
GROUP BY ct.content_type_name
ORDER BY follower_er_pct DESC;

-- Query 10: Posting Slot Performance Index
WITH overall_benchmark AS (
    SELECT AVG(engagement_rate) AS benchmark_mean_er
    FROM fact_posts
    WHERE views > 0
),
slot_performance AS (
    SELECT 
        d.day_name,
        t.hour_of_day,
        COUNT(*) AS post_count,
        ROUND(AVG(p.engagement_rate), 4) AS slot_mean_er
    FROM fact_posts p
    JOIN dim_date d ON d.date_key = p.date_key
    JOIN dim_time t ON t.time_hour_key = p.time_hour_key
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
    ROUND((s.slot_mean_er / b.benchmark_mean_er) * 100, 2) AS posting_slot_index
FROM slot_performance s
CROSS JOIN overall_benchmark b
ORDER BY posting_slot_index DESC
LIMIT 10;
