-- ====================================================================
-- FanPulse: Social Media Engagement Analysis (Sports & Entertainment)
-- Author: Lucky Sharma | Assignment: HCL Tech Data Analyst
-- File: sql/sqlite/04_views.sql
-- Description: SQLite Analytical Views
-- ====================================================================

DROP VIEW IF EXISTS vw_engagement_rate;
DROP VIEW IF EXISTS vw_best_posting_slots;
DROP VIEW IF EXISTS vw_content_type_ranking;
DROP VIEW IF EXISTS vw_top_posts;

CREATE VIEW vw_engagement_rate AS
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
    CASE 
        WHEN p.views = 0 THEN NULL
        ELSE ROUND(((p.likes + p.comments + p.shares + p.saves) * 100.0) / p.views, 4)
    END AS engagement_rate_pct,
    CASE 
        WHEN p.followers_at_post = 0 THEN NULL
        ELSE ROUND((p.total_interactions * 100.0) / p.followers_at_post, 4)
    END AS follower_adjusted_er_pct,
    p.is_viral_outlier
FROM fact_posts p
JOIN dim_platform pl ON pl.platform_id = p.platform_id
JOIN dim_content_type ct ON ct.content_type_id = p.content_type_id
JOIN dim_date d ON d.date_key = p.date_key
JOIN dim_time t ON t.time_hour_key = p.time_hour_key
WHERE p.is_deleted = 0;

CREATE VIEW vw_best_posting_slots AS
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
        ROUND(AVG(p.engagement_rate), 4) AS mean_er_pct
    FROM fact_posts p
    JOIN dim_date d ON d.date_key = p.date_key
    JOIN dim_time t ON t.time_hour_key = p.time_hour_key
    WHERE p.views > 0 AND p.is_deleted = 0
    GROUP BY d.day_name, d.day_of_week, t.hour_of_day, t.day_part
    HAVING COUNT(*) >= 30
)
SELECT 
    RANK() OVER (ORDER BY mean_er_pct DESC) AS slot_rank,
    day_name,
    day_of_week,
    hour_of_day,
    day_part,
    post_count,
    total_views,
    avg_views,
    mean_er_pct
FROM slot_aggregations;

CREATE VIEW vw_content_type_ranking AS
SELECT 
    DENSE_RANK() OVER (ORDER BY AVG(p.engagement_rate) DESC) AS rank_by_mean,
    ct.content_type_name,
    ct.format_type,
    ct.production_tier,
    COUNT(*) AS post_count,
    SUM(p.views) AS total_views,
    ROUND(AVG(p.views), 0) AS mean_views,
    SUM(p.total_interactions) AS total_interactions,
    ROUND(AVG(p.engagement_rate), 4) AS mean_engagement_rate_pct
FROM fact_posts p
JOIN dim_content_type ct ON ct.content_type_id = p.content_type_id
WHERE p.views > 0 AND p.is_deleted = 0
GROUP BY ct.content_type_name, ct.format_type, ct.production_tier;

CREATE VIEW vw_top_posts AS
SELECT 
    DENSE_RANK() OVER (ORDER BY p.engagement_rate DESC) AS rank_overall,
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
FROM fact_posts p
JOIN dim_platform pl ON pl.platform_id = p.platform_id
JOIN dim_content_type ct ON ct.content_type_id = p.content_type_id
JOIN dim_date d ON d.date_key = p.date_key
JOIN dim_time t ON t.time_hour_key = p.time_hour_key
WHERE p.views > 0 AND p.is_deleted = 0;
