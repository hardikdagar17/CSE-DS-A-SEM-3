-- ====================================================================
-- FanPulse: Social Media Engagement Analysis (Sports & Entertainment)
-- Author: Lucky Sharma | Assignment: HCL Tech Data Analyst
-- File: sql/oracle/02_load.sql
-- Description: Oracle Data Loading Scripts:
--              1. Dimension Seeding Statements (DML)
--              2. Staging Table DDL & ETL Transform Script
--              3. SQL*Loader Control File (.ctl) Specifications
-- ====================================================================

-- --------------------------------------------------------------------
-- 1. Seed Dimensions
-- --------------------------------------------------------------------

-- Seed DIM_PLATFORM
INSERT INTO DIM_PLATFORM (platform_id, platform_name, platform_category, primary_interaction) VALUES (1, 'Instagram', 'Visual & Short Video', 'Likes & Saves');
INSERT INTO DIM_PLATFORM (platform_id, platform_name, platform_category, primary_interaction) VALUES (2, 'YouTube', 'Video Streaming', 'Views & Comments');
INSERT INTO DIM_PLATFORM (platform_id, platform_name, platform_category, primary_interaction) VALUES (3, 'X', 'Microblogging & Realtime', 'Shares / Reposts');
COMMIT;

-- Seed DIM_CONTENT_TYPE
INSERT INTO DIM_CONTENT_TYPE (content_type_id, content_type_name, format_type, production_tier) VALUES (1, 'Reel/Short', 'Short-Form Video', 'High Velocity');
INSERT INTO DIM_CONTENT_TYPE (content_type_id, content_type_name, format_type, production_tier) VALUES (2, 'Meme', 'Image/Meme', 'Low Overhead');
INSERT INTO DIM_CONTENT_TYPE (content_type_id, content_type_name, format_type, production_tier) VALUES (3, 'Behind the Scenes', 'Short-Form Video', 'Medium Tier');
INSERT INTO DIM_CONTENT_TYPE (content_type_id, content_type_name, format_type, production_tier) VALUES (4, 'Match Highlights', 'Long-Form Video', 'Premium Licensed');
INSERT INTO DIM_CONTENT_TYPE (content_type_id, content_type_name, format_type, production_tier) VALUES (5, 'Trailer', 'Short-Form Video', 'Studio Studio');
INSERT INTO DIM_CONTENT_TYPE (content_type_id, content_type_name, format_type, production_tier) VALUES (6, 'Live Stream', 'Long-Form Video', 'Live Broadcast');
INSERT INTO DIM_CONTENT_TYPE (content_type_id, content_type_name, format_type, production_tier) VALUES (7, 'Interview', 'Long-Form Video', 'Studio 1-on-1');
INSERT INTO DIM_CONTENT_TYPE (content_type_id, content_type_name, format_type, production_tier) VALUES (8, 'Poll', 'Text/Interactive', 'Community');
COMMIT;

-- Seed DIM_TIME (24 Hours)
BEGIN
    FOR h IN 0..23 LOOP
        INSERT INTO DIM_TIME (time_hour_key, hour_of_day, day_part, time_band_label)
        VALUES (
            h,
            h,
            CASE 
                WHEN h BETWEEN 5 AND 11 THEN 'Morning'
                WHEN h BETWEEN 12 AND 16 THEN 'Afternoon'
                WHEN h BETWEEN 17 AND 21 THEN 'Evening'
                ELSE 'Night / Early Hours'
            END,
            LPAD(h, 2, '0') || ':00 - ' || LPAD(h, 2, '0') || ':59'
        );
    END LOOP;
    COMMIT;
END;
/

-- Seed DIM_DATE (Generating dates across 12-month timeline: Nov 2025 to Nov 2026)
DECLARE
    v_start_date DATE := TO_DATE('2025-11-20', 'YYYY-MM-DD');
    v_end_date   DATE := TO_DATE('2026-11-30', 'YYYY-MM-DD');
    v_curr_date  DATE := v_start_date;
    v_day_num    NUMBER;
BEGIN
    WHILE v_curr_date <= v_end_date LOOP
        -- Oracle: 1=Sun, 2=Mon... convert to 0=Mon, 6=Sun
        v_day_num := MOD(TO_CHAR(v_curr_date, 'D') + 5, 7);
        
        INSERT INTO DIM_DATE (
            date_key, full_date, calendar_year, calendar_quarter,
            month_num, month_name, year_month, day_of_month,
            day_of_week, day_name, is_weekend
        ) VALUES (
            TO_NUMBER(TO_CHAR(v_curr_date, 'YYYYMMDD')),
            v_curr_date,
            TO_NUMBER(TO_CHAR(v_curr_date, 'YYYY')),
            TO_NUMBER(TO_CHAR(v_curr_date, 'Q')),
            TO_NUMBER(TO_CHAR(v_curr_date, 'MM')),
            RTRIM(TO_CHAR(v_curr_date, 'Month')),
            TO_CHAR(v_curr_date, 'YYYY-MM'),
            TO_NUMBER(TO_CHAR(v_curr_date, 'DD')),
            v_day_num,
            RTRIM(TO_CHAR(v_curr_date, 'Day')),
            CASE WHEN v_day_num IN (5, 6) THEN 1 ELSE 0 END
        );
        v_curr_date := v_curr_date + 1;
    END LOOP;
    COMMIT;
END;
/

-- --------------------------------------------------------------------
-- 2. Staging Table & ETL Transform Script
-- --------------------------------------------------------------------

CREATE TABLE STG_POSTS_RAW (
    post_id             VARCHAR2(50),
    platform            VARCHAR2(50),
    content_type        VARCHAR2(50),
    title               VARCHAR2(500),
    hashtags            VARCHAR2(500),
    posted_at           VARCHAR2(50),
    posted_date         VARCHAR2(50),
    year_month          VARCHAR2(20),
    day_of_week         VARCHAR2(20),
    day_name            VARCHAR2(20),
    hour_of_day         VARCHAR2(20),
    views               VARCHAR2(50),
    likes               VARCHAR2(50),
    comments            VARCHAR2(50),
    shares              VARCHAR2(50),
    saves               VARCHAR2(50),
    followers_at_post   VARCHAR2(50),
    is_deleted          VARCHAR2(20),
    total_interactions  VARCHAR2(50),
    engagement_rate     VARCHAR2(50),
    is_viral_outlier    VARCHAR2(20)
);

-- ETL Transformation to FACT_POSTS
-- Maps natural platform & content_type strings to Dimension surrogate keys
-- and date/time components to Date and Time dimensions.
/*
INSERT INTO FACT_POSTS (
    post_id, platform_id, content_type_id, date_key, time_hour_key,
    title, hashtags, posted_at, views, likes, comments, shares, saves,
    followers_at_post, total_interactions, engagement_rate, is_viral_outlier, is_deleted
)
SELECT 
    s.post_id,
    p.platform_id,
    c.content_type_id,
    TO_NUMBER(TO_CHAR(TO_TIMESTAMP(s.posted_at, 'YYYY-MM-DD HH24:MI:SS'), 'YYYYMMDD')) AS date_key,
    TO_NUMBER(s.hour_of_day) AS time_hour_key,
    NVL(s.title, '[Untitled Post]') AS title,
    s.hashtags,
    TO_TIMESTAMP(s.posted_at, 'YYYY-MM-DD HH24:MI:SS') AS posted_at,
    TO_NUMBER(s.views) AS views,
    TO_NUMBER(s.likes) AS likes,
    TO_NUMBER(s.comments) AS comments,
    TO_NUMBER(s.shares) AS shares,
    TO_NUMBER(s.saves) AS saves,
    TO_NUMBER(s.followers_at_post) AS followers_at_post,
    TO_NUMBER(s.total_interactions) AS total_interactions,
    CASE 
        WHEN TO_NUMBER(s.views) = 0 THEN NULL
        ELSE TO_NUMBER(s.engagement_rate)
    END AS engagement_rate,
    TO_NUMBER(s.is_viral_outlier) AS is_viral_outlier,
    0 AS is_deleted
FROM STG_POSTS_RAW s
JOIN DIM_PLATFORM p ON p.platform_name = s.platform
JOIN DIM_CONTENT_TYPE c ON c.content_type_name = s.content_type
WHERE TO_NUMBER(s.is_deleted) = 0;
COMMIT;
*/

-- --------------------------------------------------------------------
-- 3. SQL*Loader (.ctl) Specification
-- --------------------------------------------------------------------
/*
-- Save this control block as 'load_fact_posts.ctl':
LOAD DATA
INFILE 'power_bi/data/Fact_Posts.csv'
BADFILE 'load_fact_posts.bad'
DISCARDFILE 'load_fact_posts.dsc'
INTO TABLE FACT_POSTS
TRUNCATE
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    post_id             CHAR(20),
    platform_id         INTEGER EXTERNAL,
    content_type_id     INTEGER EXTERNAL,
    date_key            INTEGER EXTERNAL,
    time_hour_key       INTEGER EXTERNAL,
    title               CHAR(300),
    hashtags            CHAR(300),
    posted_at           TIMESTAMP "YYYY-MM-DD HH24:MI:SS",
    views               INTEGER EXTERNAL,
    likes               INTEGER EXTERNAL,
    comments            INTEGER EXTERNAL,
    shares              INTEGER EXTERNAL,
    saves               INTEGER EXTERNAL,
    followers_at_post   INTEGER EXTERNAL,
    total_interactions  INTEGER EXTERNAL,
    engagement_rate     DECIMAL EXTERNAL NULLIF views="0",
    is_viral_outlier    INTEGER EXTERNAL,
    is_deleted          INTEGER EXTERNAL
)

-- Command to run SQL*Loader from shell:
-- sqlldr username/password@db_tns control=load_fact_posts.ctl log=load_fact_posts.log direct=true
*/
