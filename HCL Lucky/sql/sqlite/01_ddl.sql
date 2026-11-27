-- ====================================================================
-- FanPulse: Social Media Engagement Analysis (Sports & Entertainment)
-- Author: Lucky Sharma | Assignment: HCL Tech Data Analyst
-- File: sql/sqlite/01_ddl.sql
-- Description: SQLite Star Schema DDL (compatible copy of Oracle schema)
-- ====================================================================

DROP TABLE IF EXISTS fact_posts;
DROP TABLE IF EXISTS fact_posts_deleted;
DROP TABLE IF EXISTS dim_platform;
DROP TABLE IF EXISTS dim_content_type;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_time;

CREATE TABLE dim_platform (
    platform_id INTEGER PRIMARY KEY,
    platform_name TEXT NOT NULL UNIQUE,
    platform_category TEXT,
    primary_interaction TEXT
);

CREATE TABLE dim_content_type (
    content_type_id INTEGER PRIMARY KEY,
    content_type_name TEXT NOT NULL UNIQUE,
    format_type TEXT,
    production_tier TEXT
);

CREATE TABLE dim_date (
    date_key INTEGER PRIMARY KEY,
    full_date TEXT NOT NULL UNIQUE,
    calendar_year INTEGER,
    calendar_quarter INTEGER,
    month_num INTEGER,
    month_name TEXT,
    year_month TEXT,
    day_of_month INTEGER,
    day_of_week INTEGER,
    day_name TEXT,
    is_weekend INTEGER
);

CREATE TABLE dim_time (
    time_hour_key INTEGER PRIMARY KEY,
    hour_of_day INTEGER NOT NULL UNIQUE,
    day_part TEXT,
    time_band_label TEXT
);

CREATE TABLE fact_posts (
    post_id TEXT PRIMARY KEY,
    platform_id INTEGER REFERENCES dim_platform(platform_id),
    content_type_id INTEGER REFERENCES dim_content_type(content_type_id),
    date_key INTEGER REFERENCES dim_date(date_key),
    time_hour_key INTEGER REFERENCES dim_time(time_hour_key),
    title TEXT,
    hashtags TEXT,
    posted_at TEXT NOT NULL,
    views INTEGER NOT NULL,
    likes INTEGER NOT NULL,
    comments INTEGER NOT NULL,
    shares INTEGER NOT NULL,
    saves INTEGER NOT NULL,
    followers_at_post INTEGER NOT NULL,
    total_interactions INTEGER NOT NULL,
    engagement_rate REAL,
    is_viral_outlier INTEGER NOT NULL DEFAULT 0,
    is_deleted INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE fact_posts_deleted (
    post_id TEXT PRIMARY KEY,
    platform_id INTEGER,
    content_type_id INTEGER,
    date_key INTEGER,
    time_hour_key INTEGER,
    title TEXT,
    hashtags TEXT,
    posted_at TEXT NOT NULL,
    views INTEGER,
    likes INTEGER,
    comments INTEGER,
    shares INTEGER,
    saves INTEGER,
    followers_at_post INTEGER,
    total_interactions INTEGER,
    engagement_rate REAL,
    is_viral_outlier INTEGER DEFAULT 0,
    is_deleted INTEGER DEFAULT 1
);

CREATE INDEX idx_sq_platform ON fact_posts(platform_id);
CREATE INDEX idx_sq_content ON fact_posts(content_type_id);
CREATE INDEX idx_sq_date ON fact_posts(date_key);
CREATE INDEX idx_sq_time ON fact_posts(time_hour_key);
CREATE INDEX idx_sq_views ON fact_posts(views);
CREATE INDEX idx_sq_outlier ON fact_posts(is_viral_outlier);
