"""
FanPulse - Export Pre-Aggregated Dashboard Data
Author: Lucky Sharma
Role: Data Analyst Assignment (HCL Tech)

Exports rich structured data into dashboard/dashboard_data.json
for an interactive, standalone HTML5/JS dashboard.
"""

import os
import json
import sqlite3
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "fanpulse.db")
DASHBOARD_DIR = os.path.join(BASE_DIR, "dashboard")
os.makedirs(DASHBOARD_DIR, exist_ok=True)
OUTPUT_JSON = os.path.join(DASHBOARD_DIR, "dashboard_data.json")

def export():
    conn = sqlite3.connect(DB_PATH)

    # 1. Overall KPIs
    kpi_all = pd.read_sql_query("""
        SELECT 
            COUNT(*) AS total_active_posts,
            SUM(views) AS total_views,
            SUM(total_interactions) AS total_interactions,
            SUM(likes) AS total_likes,
            SUM(comments) AS total_comments,
            SUM(shares) AS total_shares,
            SUM(saves) AS total_saves,
            ROUND(AVG(views), 0) AS avg_views,
            ROUND(AVG(engagement_rate), 4) AS mean_er_pct
        FROM posts_active
        WHERE views > 0;
    """, conn).iloc[0].to_dict()

    median_er_all = float(pd.read_sql_query("SELECT engagement_rate FROM posts_active WHERE views > 0", conn)['engagement_rate'].median())
    kpi_all['median_er_pct'] = round(median_er_all, 4)

    # 2. Outlier Comparisons
    df_outliers = pd.read_sql_query("""
        SELECT 
            CASE 
                WHEN is_viral_outlier = 1 THEN 'Viral Outliers Only'
                ELSE 'Without Viral Outliers'
            END AS segment,
            COUNT(*) AS post_count,
            SUM(views) AS total_views,
            SUM(total_interactions) AS total_interactions,
            ROUND(AVG(views), 0) AS avg_views,
            ROUND(AVG(engagement_rate), 4) AS mean_er_pct
        FROM posts_active
        WHERE views > 0
        GROUP BY is_viral_outlier;
    """, conn)
    outlier_segments = df_outliers.to_dict(orient="records")

    # 3. Content Type Ranking
    df_content = pd.read_sql_query("""
        SELECT 
            rank_by_median,
            content_type,
            post_count,
            total_views,
            total_interactions,
            ROUND(mean_views, 0) AS avg_views,
            ROUND(median_views, 0) AS median_views,
            ROUND(median_engagement_rate, 4) AS median_er_pct,
            ROUND(mean_engagement_rate, 4) AS mean_er_pct
        FROM content_type_ranking
        ORDER BY rank_by_median ASC;
    """, conn)
    content_ranking = df_content.to_dict(orient="records")

    # 4. Platform Performance
    df_platform = pd.read_sql_query("""
        SELECT 
            platform,
            COUNT(*) AS active_posts,
            SUM(views) AS total_views,
            SUM(likes) AS total_likes,
            SUM(comments) AS total_comments,
            SUM(shares) AS total_shares,
            SUM(saves) AS total_saves,
            SUM(total_interactions) AS total_interactions,
            ROUND(AVG(engagement_rate), 4) AS mean_er_pct,
            ROUND((SUM(likes)*100.0)/SUM(total_interactions), 2) AS pct_likes,
            ROUND((SUM(comments)*100.0)/SUM(total_interactions), 2) AS pct_comments,
            ROUND((SUM(shares)*100.0)/SUM(total_interactions), 2) AS pct_shares,
            ROUND((SUM(saves)*100.0)/SUM(total_interactions), 2) AS pct_saves,
            SUM(is_viral_outlier) AS viral_outlier_count
        FROM posts_active
        WHERE views > 0
        GROUP BY platform
        ORDER BY mean_er_pct DESC;
    """, conn)
    platform_data = df_platform.to_dict(orient="records")

    # 5. Day of Week
    df_day = pd.read_sql_query("""
        SELECT 
            day_of_week,
            day_name,
            COUNT(*) AS post_count,
            SUM(views) AS total_views,
            ROUND(AVG(views), 0) AS avg_views,
            ROUND(AVG(engagement_rate), 4) AS mean_er_pct
        FROM posts_active
        WHERE views > 0
        GROUP BY day_of_week, day_name
        ORDER BY day_of_week ASC;
    """, conn)
    day_data = df_day.to_dict(orient="records")

    # 6. Hour of Day
    df_hour = pd.read_sql_query("""
        SELECT 
            hour_of_day,
            COUNT(*) AS post_count,
            SUM(views) AS total_views,
            ROUND(AVG(views), 0) AS avg_views,
            ROUND(AVG(engagement_rate), 4) AS mean_er_pct
        FROM posts_active
        WHERE views > 0
        GROUP BY hour_of_day
        ORDER BY hour_of_day ASC;
    """, conn)
    hour_data = df_hour.to_dict(orient="records")

    # 7. Day x Hour 7x24 Matrix
    df_matrix = pd.read_sql_query("""
        SELECT 
            day_of_week,
            day_name,
            hour_of_day,
            post_count,
            ROUND(median_engagement_rate, 4) AS median_er_pct,
            ROUND(mean_engagement_rate, 4) AS mean_er_pct
        FROM day_hour_performance
        ORDER BY day_of_week, hour_of_day;
    """, conn)
    heatmap_matrix = df_matrix.to_dict(orient="records")

    # 8. Monthly Trend (12 Months)
    df_monthly = pd.read_sql_query("""
        SELECT 
            year_month,
            COUNT(*) AS post_count,
            SUM(views) AS total_views,
            SUM(total_interactions) AS total_interactions,
            ROUND(AVG(engagement_rate), 4) AS mean_er_pct
        FROM posts_active
        WHERE views > 0
        GROUP BY year_month
        ORDER BY year_month ASC;
    """, conn)
    monthly_trend = df_monthly.to_dict(orient="records")

    # 9. Verification Sample of 10 Posts
    df_v10 = pd.read_sql_query("""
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
            pipeline_engagement_rate,
            manual_calculated_rate,
            formula_string,
            is_formula_verified
        FROM verification_sample_10
        ORDER BY sample_index ASC;
    """, conn)
    verification_10 = df_v10.to_dict(orient="records")

    # 10. Data Quality Summary
    dq_summary = {
        "total_ingested": 5000,
        "active_posts": 4830,
        "deleted_posts": 170,
        "zero_views_posts": 58,
        "viral_outliers": 364,
        "iqr_upper_bound_views": 97099
    }

    # 11. Sample 50 Active Posts for live table inspection
    df_sample50 = pd.read_sql_query("""
        SELECT 
            post_id,
            platform,
            content_type,
            title,
            posted_at,
            views,
            likes,
            comments,
            shares,
            saves,
            total_interactions,
            engagement_rate,
            is_viral_outlier
        FROM posts_active
        ORDER BY views DESC
        LIMIT 50;
    """, conn)
    sample_posts = df_sample50.to_dict(orient="records")

    payload = {
        "metadata": {
            "project_name": "FanPulse - Social Media Engagement Analysis",
            "author": "Lucky Sharma",
            "assignment": "HCL Tech Data Analyst Assignment",
            "domain": "Sports & Entertainment",
            "generated_at": "2026-11-27"
        },
        "kpi_overview": kpi_all,
        "data_quality": dq_summary,
        "outlier_segments": outlier_segments,
        "content_ranking": content_ranking,
        "platform_performance": platform_data,
        "day_of_week": day_data,
        "hour_of_day": hour_data,
        "heatmap_matrix": heatmap_matrix,
        "monthly_trend": monthly_trend,
        "verification_sample_10": verification_10,
        "sample_posts": sample_posts
    }

    with open(OUTPUT_JSON, "w") as f:
        json.dump(payload, f, indent=2)

    conn.close()
    print(f"Exported dashboard JSON successfully to {OUTPUT_JSON}")

if __name__ == "__main__":
    export()
