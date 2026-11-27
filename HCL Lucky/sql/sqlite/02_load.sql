-- ====================================================================
-- FanPulse: Social Media Engagement Analysis (Sports & Entertainment)
-- Author: Lucky Sharma | Assignment: HCL Tech Data Analyst
-- File: sql/sqlite/02_load.sql
-- Description: SQLite Data Seeding and CSV Import Instructions
-- ====================================================================

-- 1. Seed Dimensions
INSERT INTO dim_platform (platform_id, platform_name, platform_category, primary_interaction) VALUES
(1, 'Instagram', 'Visual & Short Video', 'Likes & Saves'),
(2, 'YouTube', 'Video Streaming', 'Views & Comments'),
(3, 'X', 'Microblogging & Realtime', 'Shares / Reposts');

INSERT INTO dim_content_type (content_type_id, content_type_name, format_type, production_tier) VALUES
(1, 'Reel/Short', 'Short-Form Video', 'High Velocity'),
(2, 'Meme', 'Image/Meme', 'Low Overhead'),
(3, 'Behind the Scenes', 'Short-Form Video', 'Medium Tier'),
(4, 'Match Highlights', 'Long-Form Video', 'Premium Licensed'),
(5, 'Trailer', 'Short-Form Video', 'Studio Tier'),
(6, 'Live Stream', 'Long-Form Video', 'Live Broadcast'),
(7, 'Interview', 'Long-Form Video', 'Studio 1-on-1'),
(8, 'Poll', 'Text/Interactive', 'Community');

-- CSV Import commands for SQLite CLI:
-- .mode csv
-- .import power_bi/data/Dim_Date.csv dim_date
-- .import power_bi/data/Dim_Time.csv dim_time
-- .import power_bi/data/Fact_Posts.csv fact_posts
