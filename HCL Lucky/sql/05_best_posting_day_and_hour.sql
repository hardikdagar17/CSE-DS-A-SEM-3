-- ====================================================================
-- FanPulse: Social Media Engagement Analysis
-- Project Author: Lucky Sharma | Assignment: HCL Tech Data Analyst
-- File: sql/05_best_posting_day_and_hour.sql
-- Description: Acceptance Criteria 2 - Best Posting Day and Hour Found
--
-- Excludes deleted posts and zero-view posts.
-- Evaluates both at granular day-hour level and marginal day and hour levels.
-- ====================================================================

-- 1. Top 10 Specific Posting Windows (Day + Hour Combination)
SELECT 
    day_name,
    hour_of_day,
    post_count,
    total_views,
    total_interactions,
    ROUND(mean_engagement_rate, 4) AS mean_engagement_rate_pct,
    ROUND(median_engagement_rate, 4) AS median_engagement_rate_pct
FROM day_hour_performance
WHERE post_count >= 5  -- Minimum volume threshold for statistical confidence
ORDER BY median_engagement_rate DESC
LIMIT 10;

-- 2. Best Overall Posting Day of Week (Marginal Day Performance)
SELECT 
    day_of_week,
    day_name,
    COUNT(*) AS total_posts,
    SUM(views) AS total_views,
    SUM(total_interactions) AS total_interactions,
    ROUND(AVG(views), 0) AS avg_views_per_post,
    ROUND(AVG(engagement_rate), 4) AS mean_engagement_rate_pct,
    ROUND((SUM(total_interactions) * 100.0) / SUM(views), 4) AS aggregate_engagement_rate_pct
FROM posts_active
WHERE views > 0
GROUP BY day_of_week, day_name
ORDER BY mean_engagement_rate_pct DESC;

-- 3. Best Overall Posting Hour of Day (Marginal Hour Performance)
SELECT 
    hour_of_day,
    COUNT(*) AS total_posts,
    SUM(views) AS total_views,
    SUM(total_interactions) AS total_interactions,
    ROUND(AVG(views), 0) AS avg_views_per_post,
    ROUND(AVG(engagement_rate), 4) AS mean_engagement_rate_pct,
    ROUND((SUM(total_interactions) * 100.0) / SUM(views), 4) AS aggregate_engagement_rate_pct
FROM posts_active
WHERE views > 0
GROUP BY hour_of_day
ORDER BY mean_engagement_rate_pct DESC
LIMIT 10;
