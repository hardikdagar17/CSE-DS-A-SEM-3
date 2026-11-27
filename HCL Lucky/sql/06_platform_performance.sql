-- ====================================================================
-- FanPulse: Social Media Engagement Analysis
-- Project Author: Lucky Sharma | Assignment: HCL Tech Data Analyst
-- File: sql/06_platform_performance.sql
-- Description: Platform Deep Dive (YouTube, Instagram, X)
-- ====================================================================

SELECT 
    platform,
    COUNT(*) AS active_posts,
    SUM(views) AS total_views,
    SUM(likes) AS total_likes,
    SUM(comments) AS total_comments,
    SUM(shares) AS total_shares,
    SUM(saves) AS total_saves,
    SUM(total_interactions) AS total_interactions,
    ROUND(AVG(views), 0) AS avg_views_per_post,
    ROUND(AVG(engagement_rate), 4) AS mean_engagement_rate_pct,
    ROUND((SUM(total_interactions) * 100.0) / SUM(views), 4) AS aggregate_engagement_rate_pct,
    -- Interaction Composition Percentages
    ROUND((SUM(likes) * 100.0) / SUM(total_interactions), 2) AS pct_likes,
    ROUND((SUM(comments) * 100.0) / SUM(total_interactions), 2) AS pct_comments,
    ROUND((SUM(shares) * 100.0) / SUM(total_interactions), 2) AS pct_shares,
    ROUND((SUM(saves) * 100.0) / SUM(total_interactions), 2) AS pct_saves,
    -- Viral Outlier Count
    SUM(is_viral_outlier) AS viral_outlier_count,
    ROUND((SUM(is_viral_outlier) * 100.0) / COUNT(*), 2) AS viral_outlier_rate_pct
FROM posts_active
WHERE views > 0
GROUP BY platform
ORDER BY mean_engagement_rate_pct DESC;
