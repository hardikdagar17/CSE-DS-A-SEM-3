-- ====================================================================
-- FanPulse: Social Media Engagement Analysis
-- Project Author: Lucky Sharma | Assignment: HCL Tech Data Analyst
-- File: sql/00_schema.sql
-- Description: Database schema DDL for SQLite / RDBMS
-- ====================================================================

DROP TABLE IF EXISTS posts_raw;
DROP TABLE IF EXISTS posts_cleaned;
DROP TABLE IF EXISTS posts_active;
DROP TABLE IF EXISTS posts_deleted;
DROP TABLE IF EXISTS verification_sample_10;
DROP TABLE IF EXISTS content_type_ranking;
DROP TABLE IF EXISTS day_hour_performance;

-- 1. Master Cleaned Table (contains all records with cleaning flags)
CREATE TABLE posts_cleaned (
    post_id TEXT PRIMARY KEY,
    platform TEXT NOT NULL,
    content_type TEXT NOT NULL,
    title TEXT NOT NULL,
    hashtags TEXT,
    posted_at DATETIME NOT NULL,
    posted_date DATE NOT NULL,
    year_month TEXT NOT NULL,
    day_of_week INTEGER NOT NULL,     -- 0 = Monday, 6 = Sunday
    day_name TEXT NOT NULL,
    hour_of_day INTEGER NOT NULL,     -- 0 to 23
    views INTEGER NOT NULL,
    likes INTEGER NOT NULL,
    comments INTEGER NOT NULL,
    shares INTEGER NOT NULL,
    saves INTEGER NOT NULL,
    followers_at_post INTEGER NOT NULL,
    is_deleted INTEGER NOT NULL DEFAULT 0,
    total_interactions INTEGER NOT NULL,
    engagement_rate REAL,             -- NULL when views = 0
    is_viral_outlier INTEGER NOT NULL DEFAULT 0
);

-- 2. Active Posts Table (Only active posts, excluded deleted posts)
CREATE TABLE posts_active (
    post_id TEXT PRIMARY KEY,
    platform TEXT NOT NULL,
    content_type TEXT NOT NULL,
    title TEXT NOT NULL,
    hashtags TEXT,
    posted_at DATETIME NOT NULL,
    posted_date DATE NOT NULL,
    year_month TEXT NOT NULL,
    day_of_week INTEGER NOT NULL,
    day_name TEXT NOT NULL,
    hour_of_day INTEGER NOT NULL,
    views INTEGER NOT NULL,
    likes INTEGER NOT NULL,
    comments INTEGER NOT NULL,
    shares INTEGER NOT NULL,
    saves INTEGER NOT NULL,
    followers_at_post INTEGER NOT NULL,
    is_deleted INTEGER NOT NULL DEFAULT 0,
    total_interactions INTEGER NOT NULL,
    engagement_rate REAL,
    is_viral_outlier INTEGER NOT NULL DEFAULT 0
);

-- 3. Deleted Posts Table (Archived separate table, excluded from KPIs)
CREATE TABLE posts_deleted (
    post_id TEXT PRIMARY KEY,
    platform TEXT NOT NULL,
    content_type TEXT NOT NULL,
    title TEXT NOT NULL,
    hashtags TEXT,
    posted_at DATETIME NOT NULL,
    posted_date DATE NOT NULL,
    year_month TEXT NOT NULL,
    day_of_week INTEGER NOT NULL,
    day_name TEXT NOT NULL,
    hour_of_day INTEGER NOT NULL,
    views INTEGER NOT NULL,
    likes INTEGER NOT NULL,
    comments INTEGER NOT NULL,
    shares INTEGER NOT NULL,
    saves INTEGER NOT NULL,
    followers_at_post INTEGER NOT NULL,
    is_deleted INTEGER NOT NULL DEFAULT 1,
    total_interactions INTEGER NOT NULL,
    engagement_rate REAL,
    is_viral_outlier INTEGER NOT NULL DEFAULT 0
);

-- Create performance indexes
CREATE INDEX idx_active_platform ON posts_active (platform);
CREATE INDEX idx_active_content_type ON posts_active (content_type);
CREATE INDEX idx_active_posted_at ON posts_active (posted_at);
CREATE INDEX idx_active_views ON posts_active (views);
CREATE INDEX idx_active_outlier ON posts_active (is_viral_outlier);
