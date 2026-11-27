-- ====================================================================
-- FanPulse: Social Media Engagement Analysis
-- Project Author: Lucky Sharma | Assignment: HCL Tech Data Analyst
-- File: sql/03_outlier_impact_analysis.sql
-- Description: Compares Core KPIs WITH and WITHOUT Viral Outliers
--
-- RULE:
-- Outliers flagged via IQR method on views:
-- Upper threshold = Q3 + (1.5 * IQR)
-- Deleted posts are excluded from this analysis.
-- Posts with zero views have NULL engagement rate and are excluded from averages.
-- ====================================================================

-- 1. Detailed Metric Comparison Table
WITH segment_metrics AS (
    -- All Active Posts (With Outliers)
    SELECT 
        '1. With Viral Outliers (All Active)' AS segment,
        COUNT(*) AS total_posts,
        SUM(views) AS total_views,
        SUM(total_interactions) AS total_interactions,
        ROUND(AVG(views), 2) AS avg_views,
        -- Exclude NULLs from average engagement rate
        ROUND(AVG(engagement_rate), 4) AS mean_engagement_rate_pct,
        -- Aggregate interactions / Aggregate views
        ROUND((SUM(total_interactions) * 100.0) / NULLIF(SUM(views), 0), 4) AS aggregate_engagement_rate_pct
    FROM posts_active
    WHERE views > 0

    UNION ALL

    -- Active Posts Excluding Viral Outliers
    SELECT 
        '2. Without Viral Outliers (Typical)' AS segment,
        COUNT(*) AS total_posts,
        SUM(views) AS total_views,
        SUM(total_interactions) AS total_interactions,
        ROUND(AVG(views), 2) AS avg_views,
        ROUND(AVG(engagement_rate), 4) AS mean_engagement_rate_pct,
        ROUND((SUM(total_interactions) * 100.0) / NULLIF(SUM(views), 0), 4) AS aggregate_engagement_rate_pct
    FROM posts_active
    WHERE views > 0 AND is_viral_outlier = 0

    UNION ALL

    -- Viral Outliers Only
    SELECT 
        '3. Viral Outliers Only' AS segment,
        COUNT(*) AS total_posts,
        SUM(views) AS total_views,
        SUM(total_interactions) AS total_interactions,
        ROUND(AVG(views), 2) AS avg_views,
        ROUND(AVG(engagement_rate), 4) AS mean_engagement_rate_pct,
        ROUND((SUM(total_interactions) * 100.0) / NULLIF(SUM(views), 0), 4) AS aggregate_engagement_rate_pct
    FROM posts_active
    WHERE views > 0 AND is_viral_outlier = 1
)
SELECT 
    segment,
    total_posts,
    total_views,
    total_interactions,
    avg_views,
    mean_engagement_rate_pct,
    aggregate_engagement_rate_pct
FROM segment_metrics;
