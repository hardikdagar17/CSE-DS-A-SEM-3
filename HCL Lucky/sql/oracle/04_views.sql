-- ====================================================================
-- FanPulse: Social Media Engagement Analysis (Sports & Entertainment)
-- Author: Lucky Sharma | Assignment: HCL Tech Data Analyst
-- File: sql/oracle/04_views.sql
-- Description: Oracle Analytical Views
--              1. vw_engagement_rate
--              2. vw_best_posting_slots
--              3. vw_content_type_ranking
--              4. vw_top_posts
-- ====================================================================

-- --------------------------------------------------------------------
-- VIEW 1: vw_engagement_rate
-- Standardized post-level metrics with interaction breakdowns and rates
-- --------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_engagement_rate AS
SELECT 
    p.post_id,
    pl.platform_name,
    ct.content_type_name,
    d.full_date,
    d.year_month,
    d.day_name,
    t.hour_of_day,
    t.day_part,
    p.views,
    p.likes,
    p.comments,
    p.shares,
    p.saves,
    p.total_interactions,
    p.followers_at_post,
    -- Core Engagement Rate: Null if views = 0
    CASE 
        WHEN p.views = 0 THEN NULL
        ELSE ROUND(((p.likes + p.comments + p.shares + p.saves) * 100.0) / p.views, 4)
    END AS engagement_rate_pct,
    -- Follower-adjusted rate: (interactions / followers) * 100
    CASE 
        WHEN p.followers_at_post = 0 THEN NULL
        ELSE ROUND((p.total_interactions * 100.0) / p.followers_at_post, 4)
    END AS follower_adjusted_er_pct,
    p.is_viral_outlier
FROM FACT_POSTS p
JOIN DIM_PLATFORM pl ON pl.platform_id = p.platform_id
JOIN DIM_CONTENT_TYPE ct ON ct.content_type_id = p.content_type_id
JOIN DIM_DATE d ON d.date_key = p.date_key
JOIN DIM_TIME t ON t.time_hour_key = p.time_hour_key
WHERE p.is_deleted = 0;

-- --------------------------------------------------------------------
-- VIEW 2: vw_best_posting_slots
-- Aggregated Day x Hour publishing windows filtered for N >= 30
-- Ranked by Median Engagement Rate per assignment rules
-- --------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_best_posting_slots AS
WITH slot_aggregations AS (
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
    WHERE p.views > 0 AND p.is_deleted = 0
    GROUP BY d.day_name, d.day_of_week, t.hour_of_day, t.day_part
    HAVING COUNT(*) >= 30 -- Sample size threshold
)
SELECT 
    RANK() OVER (ORDER BY median_er_pct DESC) AS slot_rank,
    day_name,
    day_of_week,
    hour_of_day,
    day_part,
    post_count,
    total_views,
    avg_views,
    median_er_pct,
    mean_er_pct
FROM slot_aggregations;

-- --------------------------------------------------------------------
-- VIEW 3: vw_content_type_ranking
-- Official Content Type Leaderboard ranked on Median Engagement Rate
-- --------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_content_type_ranking AS
SELECT 
    DENSE_RANK() OVER (ORDER BY PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY p.engagement_rate) DESC) AS rank_by_median,
    ct.content_type_name,
    ct.format_type,
    ct.production_tier,
    COUNT(*) AS post_count,
    SUM(p.views) AS total_views,
    ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY p.views), 0) AS median_views,
    ROUND(AVG(p.views), 0) AS mean_views,
    SUM(p.total_interactions) AS total_interactions,
    ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY p.engagement_rate), 4) AS median_engagement_rate_pct,
    ROUND(AVG(p.engagement_rate), 4) AS mean_engagement_rate_pct,
    ROUND(STDDEV(p.engagement_rate), 4) AS stddev_engagement_rate
FROM FACT_POSTS p
JOIN DIM_CONTENT_TYPE ct ON ct.content_type_id = p.content_type_id
WHERE p.views > 0 AND p.is_deleted = 0
GROUP BY ct.content_type_name, ct.format_type, ct.production_tier;

-- --------------------------------------------------------------------
-- VIEW 4: vw_top_posts
-- High-performing posts across platforms with interaction attribution
-- --------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_top_posts AS
SELECT 
    DENSE_RANK() OVER (ORDER BY p.engagement_rate DESC NULLS LAST) AS rank_overall,
    p.post_id,
    pl.platform_name,
    ct.content_type_name,
    p.title,
    d.full_date,
    t.hour_of_day,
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
JOIN DIM_DATE d ON d.date_key = p.date_key
JOIN DIM_TIME t ON t.time_hour_key = p.time_hour_key
WHERE p.views > 0 AND p.is_deleted = 0;
