-- ====================================================================
-- FanPulse: Social Media Engagement Analysis
-- Project Author: Lucky Sharma | Assignment: HCL Tech Data Analyst
-- File: sql/07_data_quality_audit.sql
-- Description: Comprehensive Data Quality & Edge Case Audit
--
-- Audit Requirements:
-- 1. Zero views: Counted, verified rate is NULL, excluded from averages
-- 2. Deleted posts: Counted, verified separate table, excluded from KPIs
-- 3. Viral outliers: Counted using IQR method on views
-- ====================================================================

-- 1. Overall Health Check
SELECT 
    '1. Total Records Ingested' AS check_name,
    COUNT(*) AS record_count,
    '100.00%' AS percentage_of_total
FROM posts_cleaned

UNION ALL

SELECT 
    '2. Active Posts (is_deleted = 0)',
    COUNT(*),
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM posts_cleaned), 2) || '%'
FROM posts_cleaned
WHERE is_deleted = 0

UNION ALL

SELECT 
    '3. Deleted Posts (is_deleted = 1) [Archived in posts_deleted]',
    COUNT(*),
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM posts_cleaned), 2) || '%'
FROM posts_cleaned
WHERE is_deleted = 1

UNION ALL

SELECT 
    '4. Zero-View Posts [Rate = NULL, Excluded from Averages]',
    COUNT(*),
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM posts_cleaned), 2) || '%'
FROM posts_cleaned
WHERE views = 0

UNION ALL

SELECT 
    '5. Viral Outliers [Flagged via IQR Method on Views]',
    COUNT(*),
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM posts_active WHERE views > 0), 2) || '% of active'
FROM posts_active
WHERE is_viral_outlier = 1;

-- 2. Verification of NULL rates for zero views
SELECT 
    post_id,
    platform,
    content_type,
    views,
    likes,
    comments,
    shares,
    saves,
    engagement_rate AS rate_value,
    CASE WHEN engagement_rate IS NULL THEN 'PASS: Correctly set to NULL' ELSE 'FAIL' END AS null_check_status
FROM posts_cleaned
WHERE views = 0
LIMIT 5;

-- 3. Verification of Deleted Posts Table Isolation
SELECT 
    'posts_deleted row count' AS metric,
    COUNT(*) AS val
FROM posts_deleted
UNION ALL
SELECT 
    'posts_active where is_deleted = 1 (must be 0)',
    COUNT(*)
FROM posts_active
WHERE is_deleted = 1;
