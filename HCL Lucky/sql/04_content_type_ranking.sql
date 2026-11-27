-- ====================================================================
-- FanPulse: Social Media Engagement Analysis
-- Project Author: Lucky Sharma | Assignment: HCL Tech Data Analyst
-- File: sql/04_content_type_ranking.sql
-- Description: Acceptance Criteria 3 - Top Content Types Ranked
--
-- RULE:
-- Rank content types on the MEDIAN engagement rate so one viral post
-- does not distort the ranking.
-- Deleted posts are excluded.
-- Zero views are excluded from rate calculations.
-- ====================================================================

-- Query content_type_ranking table generated with statistical aggregations
SELECT 
    rank_by_median,
    content_type,
    post_count,
    total_views,
    total_interactions,
    ROUND(mean_views, 0) AS avg_views,
    ROUND(median_views, 0) AS median_views,
    ROUND(median_engagement_rate, 4) AS median_engagement_rate_pct,
    ROUND(mean_engagement_rate, 4) AS mean_engagement_rate_pct,
    ROUND(std_engagement_rate, 4) AS std_engagement_rate,
    ROUND(iqr_engagement_rate, 4) AS iqr_engagement_rate
FROM content_type_ranking
ORDER BY rank_by_median ASC;
