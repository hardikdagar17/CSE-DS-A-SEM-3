"""
FanPulse - Data Cleaning and Validation Pipeline
Author: Lucky Sharma
Role: Data Analyst Assignment (HCL Tech)
Domain: Sports & Entertainment Social Media Engagement Analysis

Pipeline functions:
1. Loads raw social media posts data.
2. Validates schema, integrity, and data quality.
3. Implements business rules:
   - Separates deleted posts into 'posts_deleted' table and excludes them from KPIs.
   - Calculates engagement rate: (likes + comments + shares + saves) / views * 100.
   - For zero views: rate is NULL (NaN / SQL NULL), excluded from averages, logged in data quality report.
   - Uses IQR method on views to flag viral outliers (is_viral_outlier = 1).
   - Generates verification sample of 10 posts for acceptance testing.
4. Exports processed CSV files and writes directly to SQLite database 'fanpulse.db'.
"""

import os
import json
import sqlite3
import numpy as np
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DATA_PATH = os.path.join(BASE_DIR, "data", "raw", "fanpulse_raw_posts.csv")
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")
DB_PATH = os.path.join(BASE_DIR, "fanpulse.db")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")

os.makedirs(PROCESSED_DIR, exist_ok=True)
os.makedirs(REPORTS_DIR, exist_ok=True)

def clean_and_transform():
    print("=" * 60)
    print("Starting FanPulse Data Cleaning & Preparation Pipeline")
    print("=" * 60)

    # 1. Load Raw Data
    df_raw = pd.read_csv(RAW_DATA_PATH)
    initial_row_count = len(df_raw)
    print(f"Loaded {initial_row_count} raw posts from {RAW_DATA_PATH}")

    # Standardize column names
    df_raw.columns = [c.strip().lower() for c in df_raw.columns]

    # Convert timestamps
    df_raw['posted_at'] = pd.to_datetime(df_raw['posted_at'])
    df_raw['posted_date'] = df_raw['posted_at'].dt.date
    df_raw['year_month'] = df_raw['posted_at'].dt.strftime('%Y-%m')
    df_raw['day_of_week'] = df_raw['posted_at'].dt.dayofweek # 0 = Monday, 6 = Sunday
    df_raw['day_name'] = df_raw['posted_at'].dt.day_name()
    df_raw['hour_of_day'] = df_raw['posted_at'].dt.hour

    # Ensure integer types for metric counts
    metric_cols = ['views', 'likes', 'comments', 'shares', 'saves', 'followers_at_post', 'is_deleted']
    for col in metric_cols:
        df_raw[col] = pd.to_numeric(df_raw[col], errors='coerce').fillna(0).astype(int)

    # Calculate total interactions
    df_raw['total_interactions'] = df_raw['likes'] + df_raw['comments'] + df_raw['shares'] + df_raw['saves']

    # 2. Rule: Zero views -> rate is NULL, excluded from averages
    # When views > 0: engagement_rate = (total_interactions / views) * 100
    df_raw['engagement_rate'] = np.where(
        df_raw['views'] > 0,
        (df_raw['total_interactions'] / df_raw['views']) * 100.0,
        np.nan
    )
    # Round to 4 decimal places for precision
    df_raw['engagement_rate'] = df_raw['engagement_rate'].round(4)

    # 3. Rule: Deleted posts -> separate table and excluded from active KPIs
    df_deleted = df_raw[df_raw['is_deleted'] == 1].copy()
    df_active = df_raw[df_raw['is_deleted'] == 0].copy()

    # 4. Rule: Viral outliers -> IQR method on views (calculated on active posts with views > 0)
    active_with_views = df_active[df_active['views'] > 0]['views']
    q1 = active_with_views.quantile(0.25)
    q3 = active_with_views.quantile(0.75)
    iqr = q3 - q1
    iqr_multiplier = 1.5
    outlier_upper_bound = q3 + (iqr_multiplier * iqr)
    outlier_lower_bound = max(0, q1 - (iqr_multiplier * iqr))

    print(f"\nViral Outlier Detection (IQR Method on Active Posts Views):")
    print(f"  - Q1 (25th percentile): {q1:,.0f} views")
    print(f"  - Q3 (75th percentile): {q3:,.0f} views")
    print(f"  - IQR (Q3 - Q1):        {iqr:,.0f} views")
    print(f"  - Upper Bound (Q3 + 1.5*IQR): {outlier_upper_bound:,.0f} views")

    # Flag viral outliers in active dataset and master cleaned dataset
    df_raw['is_viral_outlier'] = np.where(
        (df_raw['views'] > outlier_upper_bound) & (df_raw['is_deleted'] == 0),
        1,
        0
    )
    df_active['is_viral_outlier'] = np.where(df_active['views'] > outlier_upper_bound, 1, 0)
    df_deleted['is_viral_outlier'] = 0

    num_viral_outliers = df_active['is_viral_outlier'].sum()
    print(f"  - Flagged Viral Outliers: {num_viral_outliers} posts ({num_viral_outliers/len(df_active)*100:.2f}% of active posts)")

    # 5. Data Quality Audit & Report
    zero_view_count = int((df_raw['views'] == 0).sum())
    zero_view_active_count = int((df_active['views'] == 0).sum())
    zero_view_deleted_count = int((df_deleted['views'] == 0).sum())
    deleted_count = int(len(df_deleted))
    active_count = int(len(df_active))
    duplicate_posts = int(df_raw['post_id'].duplicated().sum())

    # KPI Comparisons: With Outliers vs Without Outliers (Active Posts Only)
    active_valid_views = df_active[df_active['views'] > 0]
    active_no_outliers = df_active[(df_active['views'] > 0) & (df_active['is_viral_outlier'] == 0)]
    active_outliers_only = df_active[(df_active['views'] > 0) & (df_active['is_viral_outlier'] == 1)]

    kpi_with_outliers = {
        "post_count": int(len(active_valid_views)),
        "total_views": int(active_valid_views['views'].sum()),
        "total_interactions": int(active_valid_views['total_interactions'].sum()),
        "mean_views": round(float(active_valid_views['views'].mean()), 2),
        "median_views": round(float(active_valid_views['views'].median()), 2),
        "mean_engagement_rate_pct": round(float(active_valid_views['engagement_rate'].mean()), 4),
        "median_engagement_rate_pct": round(float(active_valid_views['engagement_rate'].median()), 4),
    }

    kpi_without_outliers = {
        "post_count": int(len(active_no_outliers)),
        "total_views": int(active_no_outliers['views'].sum()),
        "total_interactions": int(active_no_outliers['total_interactions'].sum()),
        "mean_views": round(float(active_no_outliers['views'].mean()), 2),
        "median_views": round(float(active_no_outliers['views'].median()), 2),
        "mean_engagement_rate_pct": round(float(active_no_outliers['engagement_rate'].mean()), 4),
        "median_engagement_rate_pct": round(float(active_no_outliers['engagement_rate'].median()), 4),
    }

    kpi_outliers_only = {
        "post_count": int(len(active_outliers_only)),
        "total_views": int(active_outliers_only['views'].sum()),
        "total_interactions": int(active_outliers_only['total_interactions'].sum()),
        "mean_views": round(float(active_outliers_only['views'].mean()), 2),
        "median_views": round(float(active_outliers_only['views'].median()), 2),
        "mean_engagement_rate_pct": round(float(active_outliers_only['engagement_rate'].mean()), 4),
        "median_engagement_rate_pct": round(float(active_outliers_only['engagement_rate'].median()), 4),
    }

    dq_report = {
        "dataset_name": "FanPulse Social Media Posts",
        "author": "Lucky Sharma",
        "role": "Data Analyst Assignment (HCL Tech)",
        "total_records_ingested": initial_row_count,
        "duplicate_post_ids": duplicate_posts,
        "deleted_posts_count": deleted_count,
        "deleted_posts_percentage": round(deleted_count / initial_row_count * 100, 2),
        "active_posts_count": active_count,
        "active_posts_percentage": round(active_count / initial_row_count * 100, 2),
        "zero_views_total_count": zero_view_count,
        "zero_views_in_active": zero_view_active_count,
        "zero_views_in_deleted": zero_view_deleted_count,
        "null_engagement_rates": int(df_raw['engagement_rate'].isna().sum()),
        "iqr_statistics": {
            "q1_views": float(q1),
            "q3_views": float(q3),
            "iqr_views": float(iqr),
            "upper_bound_views": float(outlier_upper_bound)
        },
        "viral_outliers_count": int(num_viral_outliers),
        "viral_outliers_percentage_of_active": round(int(num_viral_outliers) / active_count * 100, 2),
        "kpi_comparison": {
            "with_viral_outliers": kpi_with_outliers,
            "without_viral_outliers": kpi_without_outliers,
            "viral_outliers_only": kpi_outliers_only
        }
    }

    # Save DQ Report JSON
    dq_json_path = os.path.join(REPORTS_DIR, "data_quality_report.json")
    with open(dq_json_path, "w") as f:
        json.dump(dq_report, f, indent=4)
    print(f"\nData Quality Report saved to {dq_json_path}")

    # 6. Verification Sample of 10 Posts
    # Choose 10 diverse posts across platforms and content types, including 1 zero-view post and 1 viral outlier
    sample_zero = df_raw[df_raw['views'] == 0].head(1)
    sample_viral = df_active[df_active['is_viral_outlier'] == 1].head(1)
    sample_regular = df_active[df_active['is_viral_outlier'] == 0].sample(8, random_state=42)
    sample_10 = pd.concat([sample_zero, sample_viral, sample_regular]).reset_index(drop=True)
    
    # Calculate hand verification column
    verification_records = []
    for idx, r in sample_10.iterrows():
        likes = r['likes']
        comments = r['comments']
        shares = r['shares']
        saves = r['saves']
        views = r['views']
        total_int = likes + comments + shares + saves
        
        if views == 0:
            calc_rate = None
            rate_str = "NULL (Zero views)"
            is_valid = (pd.isna(r['engagement_rate']))
        else:
            calc_rate = round(((total_int) / views) * 100.0, 4)
            rate_str = f"{calc_rate:.4f}%"
            is_valid = (abs(calc_rate - r['engagement_rate']) < 0.0001)

        verification_records.append({
            "sample_index": idx + 1,
            "post_id": r['post_id'],
            "platform": r['platform'],
            "content_type": r['content_type'],
            "views": views,
            "likes": likes,
            "comments": comments,
            "shares": shares,
            "saves": saves,
            "total_interactions": total_int,
            "pipeline_engagement_rate": r['engagement_rate'],
            "manual_calculated_rate": calc_rate,
            "formula_string": f"({likes} + {comments} + {shares} + {saves}) / {views} * 100 = {rate_str}" if views > 0 else f"0 views -> rate is NULL",
            "is_formula_verified": bool(is_valid)
        })

    df_verification_10 = pd.DataFrame(verification_records)
    verif_csv_path = os.path.join(PROCESSED_DIR, "verification_sample_10.csv")
    df_verification_10.to_csv(verif_csv_path, index=False)
    print(f"10-Post Verification Sample saved to {verif_csv_path}")

    # 7. Content Type Ranking on Median Engagement Rate
    content_ranking = df_active[df_active['views'] > 0].groupby('content_type').agg(
        post_count=('post_id', 'count'),
        total_views=('views', 'sum'),
        total_interactions=('total_interactions', 'sum'),
        mean_views=('views', 'mean'),
        median_views=('views', 'median'),
        median_engagement_rate=('engagement_rate', 'median'),
        mean_engagement_rate=('engagement_rate', 'mean'),
        std_engagement_rate=('engagement_rate', 'std'),
        iqr_engagement_rate=('engagement_rate', lambda x: x.quantile(0.75) - x.quantile(0.25))
    ).reset_index()

    # Sort strictly by median_engagement_rate descending per rules
    content_ranking = content_ranking.sort_values('median_engagement_rate', ascending=False).reset_index(drop=True)
    content_ranking['rank_by_median'] = content_ranking.index + 1
    content_ranking_csv = os.path.join(PROCESSED_DIR, "content_type_ranking.csv")
    content_ranking.to_csv(content_ranking_csv, index=False)
    print(f"Content Type Ranking saved to {content_ranking_csv}")

    # 8. Best Posting Day and Hour Analysis
    day_hour_agg = df_active[df_active['views'] > 0].groupby(['day_of_week', 'day_name', 'hour_of_day']).agg(
        post_count=('post_id', 'count'),
        total_views=('views', 'sum'),
        total_interactions=('total_interactions', 'sum'),
        mean_engagement_rate=('engagement_rate', 'mean'),
        median_engagement_rate=('engagement_rate', 'median')
    ).reset_index()

    day_hour_agg = day_hour_agg.sort_values('median_engagement_rate', ascending=False).reset_index(drop=True)
    day_hour_csv = os.path.join(PROCESSED_DIR, "day_hour_performance.csv")
    day_hour_agg.to_csv(day_hour_csv, index=False)

    # 9. Save Cleaned Datasets to CSV
    master_clean_csv = os.path.join(PROCESSED_DIR, "fanpulse_master_clean.csv")
    active_posts_csv = os.path.join(PROCESSED_DIR, "posts_active.csv")
    deleted_posts_csv = os.path.join(PROCESSED_DIR, "posts_deleted.csv")

    df_raw.to_csv(master_clean_csv, index=False)
    df_active.to_csv(active_posts_csv, index=False)
    df_deleted.to_csv(deleted_posts_csv, index=False)

    print(f"Exported Processed CSVs:")
    print(f"  - Master Clean: {master_clean_csv} ({len(df_raw)} rows)")
    print(f"  - Active Posts: {active_posts_csv} ({len(df_active)} rows)")
    print(f"  - Deleted Posts: {deleted_posts_csv} ({len(df_deleted)} rows)")

    # 10. Load into SQLite Database (fanpulse.db)
    print(f"\nWriting structured tables into SQLite DB: {DB_PATH}")
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Create tables
    df_raw.to_sql("posts_cleaned", conn, if_exists="replace", index=False)
    df_active.to_sql("posts_active", conn, if_exists="replace", index=False)
    df_deleted.to_sql("posts_deleted", conn, if_exists="replace", index=False)
    df_verification_10.to_sql("verification_sample_10", conn, if_exists="replace", index=False)
    content_ranking.to_sql("content_type_ranking", conn, if_exists="replace", index=False)
    day_hour_agg.to_sql("day_hour_performance", conn, if_exists="replace", index=False)

    # Summary table for data quality
    dq_summary_df = pd.DataFrame([
        {"metric": "total_ingested_posts", "value": initial_row_count},
        {"metric": "active_posts", "value": active_count},
        {"metric": "deleted_posts", "value": deleted_count},
        {"metric": "zero_views_posts", "value": zero_view_count},
        {"metric": "viral_outliers_count", "value": int(num_viral_outliers)},
        {"metric": "outlier_iqr_threshold_views", "value": float(outlier_upper_bound)},
        {"metric": "active_mean_engagement_rate_pct", "value": kpi_with_outliers["mean_engagement_rate_pct"]},
        {"metric": "active_median_engagement_rate_pct", "value": kpi_with_outliers["median_engagement_rate_pct"]},
        {"metric": "no_outliers_mean_engagement_rate_pct", "value": kpi_without_outliers["mean_engagement_rate_pct"]},
        {"metric": "no_outliers_median_engagement_rate_pct", "value": kpi_without_outliers["median_engagement_rate_pct"]}
    ])
    dq_summary_df.to_sql("data_quality_summary", conn, if_exists="replace", index=False)

    # Create Indexes for fast querying
    cursor.execute("CREATE INDEX idx_active_platform ON posts_active (platform);")
    cursor.execute("CREATE INDEX idx_active_content_type ON posts_active (content_type);")
    cursor.execute("CREATE INDEX idx_active_posted_at ON posts_active (posted_at);")
    cursor.execute("CREATE INDEX idx_active_viral ON posts_active (is_viral_outlier);")

    conn.commit()
    conn.close()
    print("Database indexing and table creation complete.")
    print("Pipeline executed successfully!")

if __name__ == "__main__":
    clean_and_transform()
