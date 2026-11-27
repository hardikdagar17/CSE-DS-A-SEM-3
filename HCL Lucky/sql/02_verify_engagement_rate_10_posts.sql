-- ====================================================================
-- FanPulse: Social Media Engagement Analysis
-- Project Author: Lucky Sharma | Assignment: HCL Tech Data Analyst
-- File: sql/02_verify_engagement_rate_10_posts.sql
-- Description: Acceptance Criteria 1 - Document and verify engagement rate
--              formula on 10 sample posts.
--
-- FORMULA DEFINITION:
-- Engagement Rate (%) = ((likes + comments + shares + saves) / views) * 100
-- Special Condition:
-- When views = 0, Engagement Rate is NULL, excluded from averages,
-- and tracked in data quality audit.
-- ====================================================================

SELECT 
    sample_index,
    post_id,
    platform,
    content_type,
    views,
    likes,
    comments,
    shares,
    saves,
    total_interactions,
    -- Compute Engagement Rate directly in SQL using CASE to guard against zero views
    CASE 
        WHEN views = 0 THEN NULL
        ELSE ROUND(((likes + comments + shares + saves) * 100.0) / views, 4)
    END AS sql_computed_engagement_rate,
    pipeline_engagement_rate,
    manual_calculated_rate,
    formula_string,
    CASE
        WHEN views = 0 AND pipeline_engagement_rate IS NULL THEN 'VERIFIED (Zero views -> NULL)'
        WHEN ABS(ROUND(((likes + comments + shares + saves) * 100.0) / views, 4) - pipeline_engagement_rate) < 0.0001 THEN 'VERIFIED (Exact Match)'
        ELSE 'MISMATCH'
    END AS verification_status
FROM verification_sample_10
ORDER BY sample_index ASC;
