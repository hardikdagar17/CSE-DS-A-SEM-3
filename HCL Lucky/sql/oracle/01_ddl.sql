-- ====================================================================
-- FanPulse: Social Media Engagement Analysis (Sports & Entertainment)
-- Author: Lucky Sharma | Assignment: HCL Tech Data Analyst
-- File: sql/oracle/01_ddl.sql
-- Description: Oracle Database 19c/21c/23c Schema DDL
--              Tables, Primary Keys, Foreign Keys, Check Constraints,
--              and Performance Indexes for Star Schema.
-- ====================================================================

-- Drop existing tables and constraints
BEGIN
    FOR t IN (SELECT table_name FROM user_tables WHERE table_name IN (
        'FACT_POSTS', 'FACT_POSTS_DELETED', 'DIM_PLATFORM', 'DIM_CONTENT_TYPE', 'DIM_DATE', 'DIM_TIME'
    )) LOOP
        EXECUTE IMMEDIATE 'DROP TABLE ' || t.table_name || ' CASCADE CONSTRAINTS PURGE';
    END LOOP;
END;
/

-- --------------------------------------------------------------------
-- 1. Dimension Tables
-- --------------------------------------------------------------------

-- Platform Dimension
CREATE TABLE DIM_PLATFORM (
    platform_id         NUMBER(4)           CONSTRAINT pk_dim_platform PRIMARY KEY,
    platform_name       VARCHAR2(50)        NOT NULL CONSTRAINT uq_platform_name UNIQUE,
    platform_category   VARCHAR2(50)        DEFAULT 'Social Media',
    primary_interaction VARCHAR2(50)        DEFAULT 'Mixed',
    created_at          DATE                DEFAULT SYSDATE NOT NULL
);

-- Content Type Dimension
CREATE TABLE DIM_CONTENT_TYPE (
    content_type_id     NUMBER(4)           CONSTRAINT pk_dim_content_type PRIMARY KEY,
    content_type_name   VARCHAR2(50)        NOT NULL CONSTRAINT uq_content_type_name UNIQUE,
    format_type         VARCHAR2(30)        CHECK (format_type IN ('Short-Form Video', 'Long-Form Video', 'Image/Meme', 'Text/Interactive', 'Hybrid')),
    production_tier     VARCHAR2(30)        DEFAULT 'Standard',
    created_at          DATE                DEFAULT SYSDATE NOT NULL
);

-- Date Dimension
CREATE TABLE DIM_DATE (
    date_key            NUMBER(8)           CONSTRAINT pk_dim_date PRIMARY KEY, -- Format: YYYYMMDD
    full_date           DATE                NOT NULL CONSTRAINT uq_full_date UNIQUE,
    calendar_year       NUMBER(4)           NOT NULL,
    calendar_quarter    NUMBER(1)           CHECK (calendar_quarter BETWEEN 1 AND 4),
    month_num           NUMBER(2)           CHECK (month_num BETWEEN 1 AND 12),
    month_name          VARCHAR2(20)        NOT NULL,
    year_month          VARCHAR2(7)         NOT NULL, -- YYYY-MM
    day_of_month        NUMBER(2)           CHECK (day_of_month BETWEEN 1 AND 31),
    day_of_week         NUMBER(1)           NOT NULL CHECK (day_of_week BETWEEN 0 AND 6), -- 0=Mon, 6=Sun
    day_name            VARCHAR2(15)        NOT NULL,
    is_weekend          NUMBER(1)           DEFAULT 0 CHECK (is_weekend IN (0, 1))
);

-- Time (Hour) Dimension
CREATE TABLE DIM_TIME (
    time_hour_key       NUMBER(2)           CONSTRAINT pk_dim_time PRIMARY KEY, -- 0 to 23
    hour_of_day         NUMBER(2)           NOT NULL CHECK (hour_of_day BETWEEN 0 AND 23),
    day_part            VARCHAR2(20)        NOT NULL, -- Morning, Afternoon, Evening, Night
    time_band_label     VARCHAR2(30)        NOT NULL  -- e.g., '10:00 - 11:00'
);

-- --------------------------------------------------------------------
-- 2. Fact Tables
-- --------------------------------------------------------------------

-- Main Active Posts Fact Table (Excludes Deleted Posts)
CREATE TABLE FACT_POSTS (
    post_id             VARCHAR2(20)        CONSTRAINT pk_fact_posts PRIMARY KEY,
    platform_id         NUMBER(4)           NOT NULL CONSTRAINT fk_posts_platform REFERENCES DIM_PLATFORM(platform_id),
    content_type_id     NUMBER(4)           NOT NULL CONSTRAINT fk_posts_content REFERENCES DIM_CONTENT_TYPE(content_type_id),
    date_key            NUMBER(8)           NOT NULL CONSTRAINT fk_posts_date REFERENCES DIM_DATE(date_key),
    time_hour_key       NUMBER(2)           NOT NULL CONSTRAINT fk_posts_time REFERENCES DIM_TIME(time_hour_key),
    title               VARCHAR2(300)       DEFAULT '[Untitled Post]',
    hashtags            VARCHAR2(300),
    posted_at           TIMESTAMP           NOT NULL,
    views               NUMBER(12)          NOT NULL CHECK (views >= 0),
    likes               NUMBER(10)          DEFAULT 0 CHECK (likes >= 0),
    comments            NUMBER(10)          DEFAULT 0 CHECK (comments >= 0),
    shares              NUMBER(10)          DEFAULT 0 CHECK (shares >= 0),
    saves               NUMBER(10)          DEFAULT 0 CHECK (saves >= 0),
    followers_at_post   NUMBER(12)          DEFAULT 0 CHECK (followers_at_post >= 0),
    total_interactions  NUMBER(10)          DEFAULT 0 CHECK (total_interactions >= 0),
    engagement_rate     NUMBER(8,4),        -- Strictly NULL when views = 0
    is_viral_outlier    NUMBER(1)           DEFAULT 0 CHECK (is_viral_outlier IN (0, 1)),
    is_deleted          NUMBER(1)           DEFAULT 0 CHECK (is_deleted = 0)
);

-- Quarantined Deleted Posts Table
CREATE TABLE FACT_POSTS_DELETED (
    post_id             VARCHAR2(20)        CONSTRAINT pk_fact_deleted PRIMARY KEY,
    platform_id         NUMBER(4)           NOT NULL CONSTRAINT fk_del_platform REFERENCES DIM_PLATFORM(platform_id),
    content_type_id     NUMBER(4)           NOT NULL CONSTRAINT fk_del_content REFERENCES DIM_CONTENT_TYPE(content_type_id),
    date_key            NUMBER(8)           NOT NULL CONSTRAINT fk_del_date REFERENCES DIM_DATE(date_key),
    time_hour_key       NUMBER(2)           NOT NULL CONSTRAINT fk_del_time REFERENCES DIM_TIME(time_hour_key),
    title               VARCHAR2(300),
    hashtags            VARCHAR2(300),
    posted_at           TIMESTAMP           NOT NULL,
    views               NUMBER(12)          DEFAULT 0,
    likes               NUMBER(10)          DEFAULT 0,
    comments            NUMBER(10)          DEFAULT 0,
    shares              NUMBER(10)          DEFAULT 0,
    saves               NUMBER(10)          DEFAULT 0,
    followers_at_post   NUMBER(12)          DEFAULT 0,
    total_interactions  NUMBER(10)          DEFAULT 0,
    engagement_rate     NUMBER(8,4),
    is_viral_outlier    NUMBER(1)           DEFAULT 0,
    is_deleted          NUMBER(1)           DEFAULT 1 CHECK (is_deleted = 1),
    deletion_reason     VARCHAR2(100)       DEFAULT 'Policy / Takedown / User Action'
);

-- --------------------------------------------------------------------
-- 3. Performance Indexes
-- --------------------------------------------------------------------

CREATE INDEX idx_fp_platform_id      ON FACT_POSTS (platform_id);
CREATE INDEX idx_fp_content_type_id  ON FACT_POSTS (content_type_id);
CREATE INDEX idx_fp_date_key         ON FACT_POSTS (date_key);
CREATE INDEX idx_fp_time_hour_key    ON FACT_POSTS (time_hour_key);
CREATE INDEX idx_fp_views            ON FACT_POSTS (views);
CREATE INDEX idx_fp_engagement_rate  ON FACT_POSTS (engagement_rate);
CREATE INDEX idx_fp_is_viral_outlier ON FACT_POSTS (is_viral_outlier);
CREATE INDEX idx_fp_posted_at        ON FACT_POSTS (posted_at);

-- Composite Index for fast Day x Hour heatmap matrix aggregations
CREATE INDEX idx_fp_day_hour_er      ON FACT_POSTS (date_key, time_hour_key, engagement_rate);

COMMENT ON TABLE FACT_POSTS IS 'Star Schema Fact Table: Active social media posts cleaned of deleted records and anomalies.';
COMMENT ON COLUMN FACT_POSTS.engagement_rate IS 'Engagement Rate = ((likes+comments+shares+saves)/views)*100. NULL when views = 0.';
COMMENT ON COLUMN FACT_POSTS.is_viral_outlier IS 'Flagged via Tukey IQR threshold: 1 if views > Q3 + 1.5*IQR, else 0.';
