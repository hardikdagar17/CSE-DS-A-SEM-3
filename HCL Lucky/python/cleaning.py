"""
FanPulse - Data Cleaning, Quality Logging, and Feature Pipeline
Author: Lucky Sharma
Role: Data Analyst Assignment (HCL Tech)
Domain: Sports & Entertainment Social Media Engagement Analysis

Pipeline actions:
1. Loads raw social media posts with injected quality issues.
2. Fixes and logs:
   - Duplicates removal (exact & post_id collisions)
   - Mixed date format standardization to ISO 8601
   - Text standardization (platform and content_type casing, trimming, aliases)
   - Missing value imputation and handling
   - Negative values correction
   - Inconsistent count resolution (interactions exceeding views)
   - Deleted posts isolation
   - Zero-views rate assignment (rate = NULL / np.nan)
   - Engagement rate computation: (likes + comments + shares + saves) / views * 100
   - Feature extraction: day_of_week, day_name, hour_of_day, year_month
   - Viral outlier detection using Tukey's IQR method on views
3. Saves:
   - data/processed/data_quality_log.csv
   - docs/DATA_QUALITY_REPORT.md
   - data/processed/posts_clean.csv
   - data/processed/deleted_posts.csv
   - data/processed/outliers_flagged.csv
   - Updates SQLite database fanpulse.db
"""

import os
import json
import sqlite3
import numpy as np
import pandas as pd
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_PATH = os.path.join(BASE_DIR, "data", "raw", "fanpulse_raw_posts.csv")
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")
DOCS_DIR = os.path.join(BASE_DIR, "docs")
DB_PATH = os.path.join(BASE_DIR, "fanpulse.db")

os.makedirs(PROCESSED_DIR, exist_ok=True)
os.makedirs(DOCS_DIR, exist_ok=True)

def run_cleaning_pipeline():
    print("=" * 80)
    print("  FANPULSE: STARTING COMPREHENSIVE DATA CLEANING & QUALITY AUDIT")
    print("=" * 80)

    # Ingest Raw Data
    df_raw = pd.read_csv(RAW_PATH)
    initial_count = len(df_raw)
    print(f"Loaded raw dataset with {initial_count} rows from {RAW_PATH}")

    quality_logs = []

    def log_fix(issue_type, description, records_affected, action_taken, records_before, records_after):
        quality_logs.append({
            "issue_type": issue_type,
            "description": description,
            "records_affected": int(records_affected),
            "action_taken": action_taken,
            "records_before": int(records_before),
            "records_after": int(records_after),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        print(f"  [{issue_type}] {description} -> {action_taken} ({records_affected} affected)")

    # -------------------------------------------------------------
    # 1. Deduplication
    # -------------------------------------------------------------
    before_dup = len(df_raw)
    dup_id_mask = df_raw.duplicated(subset=['post_id'], keep='first')
    num_dups = int(dup_id_mask.sum())
    df = df_raw.drop_duplicates(subset=['post_id'], keep='first').copy()
    after_dup = len(df)
    log_fix(
        issue_type="Duplicates",
        description="Duplicate post_id records and identical duplicate rows",
        records_affected=num_dups,
        action_taken="Removed duplicate rows keeping first occurrence",
        records_before=before_dup,
        records_after=after_dup
    )

    # -------------------------------------------------------------
    # 2. Text Normalization: Inconsistent casing & whitespace
    # -------------------------------------------------------------
    # Platform mapping
    platform_dirty_mask = df['platform'].str.strip().str.lower().ne(df['platform'])
    df['platform'] = df['platform'].astype(str).str.strip()
    platform_map = {
        'youtube': 'YouTube',
        'instagram': 'Instagram',
        'x': 'X',
        'twitter': 'X'
    }
    df['platform'] = df['platform'].apply(lambda x: platform_map.get(x.lower(), x.title()))
    num_platform_fixed = int(platform_dirty_mask.sum())
    log_fix(
        issue_type="Text Inconsistency",
        description="Inconsistent casing, trailing whitespace, and legacy aliases in platform",
        records_affected=num_platform_fixed,
        action_taken="Trimmed whitespace, standardized to canonical names ['YouTube', 'Instagram', 'X'], mapped 'Twitter' to 'X'",
        records_before=len(df),
        records_after=len(df)
    )

    # Content Type mapping
    ct_raw = df['content_type'].copy()
    df['content_type'] = df['content_type'].astype(str).str.strip()
    ct_map = {
        'match highlights': 'Match Highlights',
        'reel/short': 'Reel/Short',
        'reels': 'Reel/Short',
        'behind the scenes': 'Behind the Scenes',
        'interview': 'Interview',
        'live stream': 'Live Stream',
        'meme': 'Meme',
        'poll': 'Poll',
        'trailer': 'Trailer'
    }
    df['content_type'] = df['content_type'].apply(lambda x: ct_map.get(x.lower(), x.title()))
    num_ct_fixed = int((ct_raw != df['content_type']).sum())
    log_fix(
        issue_type="Text Inconsistency",
        description="Inconsistent casing, whitespace, and 'reels' aliases in content_type",
        records_affected=num_ct_fixed,
        action_taken="Standardized to 8 canonical categories: Match Highlights, Reel/Short, Behind the Scenes, Interview, Live Stream, Meme, Poll, Trailer",
        records_before=len(df),
        records_after=len(df)
    )

    # -------------------------------------------------------------
    # 3. Missing Values Imputation & Resolution
    # -------------------------------------------------------------
    # Missing titles
    missing_title_count = int(df['title'].isna().sum())
    df['title'] = df['title'].fillna("[Exclusive Untitled Post]")
    log_fix(
        issue_type="Missing Values",
        description="Null or missing post titles",
        records_affected=missing_title_count,
        action_taken="Imputed missing titles with placeholder '[Exclusive Untitled Post]'",
        records_before=len(df),
        records_after=len(df)
    )

    # Missing hashtags
    missing_ht_count = int(df['hashtags'].isna().sum())
    df['hashtags'] = df['hashtags'].fillna("")
    if missing_ht_count > 0:
        log_fix(
            issue_type="Missing Values",
            description="Null hashtags",
            records_affected=missing_ht_count,
            action_taken="Filled null hashtags with empty string",
            records_before=len(df),
            records_after=len(df)
        )

    # Missing followers_at_post
    missing_followers_count = int(df['followers_at_post'].isna().sum())
    median_followers = df['followers_at_post'].median()
    df['followers_at_post'] = df['followers_at_post'].fillna(median_followers).astype(int)
    log_fix(
        issue_type="Missing Values",
        description="Null values in followers_at_post count",
        records_affected=missing_followers_count,
        action_taken=f"Imputed with channel median follower benchmark ({int(median_followers):,})",
        records_before=len(df),
        records_after=len(df)
    )

    # Missing views: If views is NaN, treat as zero-view post
    missing_views_count = int(df['views'].isna().sum())
    df['views'] = df['views'].fillna(0)
    log_fix(
        issue_type="Missing Values",
        description="Null values in post views metric",
        records_affected=missing_views_count,
        action_taken="Treated as unpublished/failed upload: set views to 0 with NULL engagement rate",
        records_before=len(df),
        records_after=len(df)
    )

    # Missing interaction metrics (likes, comments, shares, saves)
    int_cols = ['likes', 'comments', 'shares', 'saves']
    missing_ints_total = 0
    for col in int_cols:
        col_missing = int(df[col].isna().sum())
        missing_ints_total += col_missing
        df[col] = df[col].fillna(0)
    log_fix(
        issue_type="Missing Values",
        description="Null values across likes, comments, shares, or saves",
        records_affected=missing_ints_total,
        action_taken="Imputed missing interaction metrics with 0",
        records_before=len(df),
        records_after=len(df)
    )

    # -------------------------------------------------------------
    # 4. Negative Counts Correction
    # -------------------------------------------------------------
    neg_views_count = int((df['views'] < 0).sum())
    df['views'] = df['views'].apply(lambda x: abs(int(x)) if pd.notna(x) else 0)
    
    neg_interactions_count = 0
    for col in int_cols:
        col_neg = int((df[col] < 0).sum())
        neg_interactions_count += col_neg
        df[col] = df[col].apply(lambda x: abs(int(x)) if pd.notna(x) else 0)

    log_fix(
        issue_type="Negative Counts",
        description="Corrupted negative metric values in views and interaction counts",
        records_affected=neg_views_count + neg_interactions_count,
        action_taken="Normalized sign errors by converting negative integers to absolute values",
        records_before=len(df),
        records_after=len(df)
    )

    # Ensure integer types for metrics
    for col in ['views', 'likes', 'comments', 'shares', 'saves', 'followers_at_post']:
        df[col] = df[col].astype(int)

    # -------------------------------------------------------------
    # 5. Inconsistent Counts (Interactions > Views)
    # -------------------------------------------------------------
    df['total_interactions'] = df['likes'] + df['comments'] + df['shares'] + df['saves']
    inconsistent_mask = (df['views'] > 0) & (df['total_interactions'] > df['views'])
    num_inconsistent = int(inconsistent_mask.sum())

    # Fix: Cap interaction metrics so total interactions cannot exceed 35% of total views
    for idx in df[inconsistent_mask].index:
        v = df.loc[idx, 'views']
        tot = df.loc[idx, 'total_interactions']
        cap_ratio = 0.35 * v / tot
        df.loc[idx, 'likes'] = max(1, int(df.loc[idx, 'likes'] * cap_ratio))
        df.loc[idx, 'comments'] = max(1, int(df.loc[idx, 'comments'] * cap_ratio))
        df.loc[idx, 'shares'] = max(1, int(df.loc[idx, 'shares'] * cap_ratio))
        df.loc[idx, 'saves'] = max(1, int(df.loc[idx, 'saves'] * cap_ratio))

    df['total_interactions'] = df['likes'] + df['comments'] + df['shares'] + df['saves']
    log_fix(
        issue_type="Inconsistent Counts",
        description="Impossible metric condition where interactions exceeded total views",
        records_affected=num_inconsistent,
        action_taken="Re-scaled interaction counts proportionally to realistic ceiling (<= 35% of post views)",
        records_before=len(df),
        records_after=len(df)
    )

    # -------------------------------------------------------------
    # 6. Mixed Date Formats Standardization
    # -------------------------------------------------------------
    raw_dates = df['posted_at'].copy()
    # Parse with format='mixed' to handle ISO, slashes, AM/PM, and dashes
    df['posted_at'] = pd.to_datetime(df['posted_at'], errors='coerce', format='mixed')
    
    # Feature extraction
    df['posted_date'] = df['posted_at'].dt.date.astype(str)
    df['year_month'] = df['posted_at'].dt.strftime('%Y-%m')
    df['day_of_week'] = df['posted_at'].dt.dayofweek # 0 = Monday, 6 = Sunday
    df['day_name'] = df['posted_at'].dt.day_name()
    df['hour_of_day'] = df['posted_at'].dt.hour
    df['posted_at'] = df['posted_at'].dt.strftime('%Y-%m-%d %H:%M:%S')

    num_dates_standardized = int((raw_dates != df['posted_at']).sum())
    log_fix(
        issue_type="Mixed Date Formats",
        description="Mixed date timestamp formats (US slashes, EU dashes, ISO-T, 12-hr AM/PM)",
        records_affected=num_dates_standardized,
        action_taken="Standardized all timestamps to ISO 8601 (YYYY-MM-DD HH:MM:SS) and extracted calendar features",
        records_before=len(df),
        records_after=len(df)
    )

    # -------------------------------------------------------------
    # 7. Deleted Posts Standardization & Quarantining
    # -------------------------------------------------------------
    # Standardize is_deleted to 0 or 1
    def clean_is_deleted(val):
        if pd.isna(val):
            return 0
        s = str(val).strip().lower()
        if s in ['1', 'true', 'yes', 't']:
            return 1
        return 0

    df['is_deleted'] = df['is_deleted'].apply(clean_is_deleted)
    deleted_posts_count = int((df['is_deleted'] == 1).sum())

    # Separate into deleted and active datasets
    df_deleted = df[df['is_deleted'] == 1].copy()
    df_active = df[df['is_deleted'] == 0].copy()

    log_fix(
        issue_type="Deleted Posts",
        description="Posts flagged as deleted due to takedowns, embargoes, or moderation",
        records_affected=deleted_posts_count,
        action_taken="Quarantined into separate archival table 'deleted_posts.csv' and excluded from active KPI analysis",
        records_before=len(df),
        records_after=len(df_active)
    )

    # -------------------------------------------------------------
    # 8. Engagement Rate Computation & Zero Views Rule
    # -------------------------------------------------------------
    # Engagement rate = (total_interactions / views) * 100
    # Rule: When views == 0, rate is NULL (np.nan), excluded from averages
    zero_views_active_count = int((df_active['views'] == 0).sum())
    zero_views_total_count = int((df['views'] == 0).sum())

    df['engagement_rate'] = np.where(
        df['views'] > 0,
        ((df['total_interactions'] * 100.0) / df['views']).round(4),
        np.nan
    )
    df_active['engagement_rate'] = np.where(
        df_active['views'] > 0,
        ((df_active['total_interactions'] * 100.0) / df_active['views']).round(4),
        np.nan
    )
    df_deleted['engagement_rate'] = np.where(
        df_deleted['views'] > 0,
        ((df_deleted['total_interactions'] * 100.0) / df_deleted['views']).round(4),
        np.nan
    )

    log_fix(
        issue_type="Zero Views Handling",
        description="Posts with zero views (unpublished / zero reach)",
        records_affected=zero_views_total_count,
        action_taken="Assigned NULL (NaN) engagement rate to guard against division-by-zero; excluded from KPI averages",
        records_before=len(df),
        records_after=len(df)
    )

    # -------------------------------------------------------------
    # 9. Viral Outliers Flagging (IQR Method on Views)
    # -------------------------------------------------------------
    active_valid_views = df_active[df_active['views'] > 0]['views']
    q1 = float(active_valid_views.quantile(0.25))
    q3 = float(active_valid_views.quantile(0.75))
    iqr = q3 - q1
    iqr_multiplier = 1.5
    outlier_upper_bound = q3 + (iqr_multiplier * iqr)

    df['is_viral_outlier'] = np.where(
        (df['views'] > outlier_upper_bound) & (df['is_deleted'] == 0),
        1,
        0
    )
    df_active['is_viral_outlier'] = np.where(df_active['views'] > outlier_upper_bound, 1, 0)
    df_deleted['is_viral_outlier'] = 0

    df_outliers = df_active[df_active['is_viral_outlier'] == 1].copy()
    num_outliers = len(df_outliers)

    log_fix(
        issue_type="Viral Outliers",
        description=f"Viral outlier view spikes exceeding Tukey's IQR fence (Q3 + 1.5*IQR = {outlier_upper_bound:,.0f} views)",
        records_affected=num_outliers,
        action_taken="Flagged in column 'is_viral_outlier' and exported to 'outliers_flagged.csv' for dual-baseline tracking",
        records_before=len(df_active),
        records_after=len(df_active)
    )

    # -------------------------------------------------------------
    # 10. Export Processed Data & Logs
    # -------------------------------------------------------------
    df_log = pd.DataFrame(quality_logs)
    log_csv_path = os.path.join(PROCESSED_DIR, "data_quality_log.csv")
    df_log.to_csv(log_csv_path, index=False)
    print(f"\nSaved Quality Log to {log_csv_path}")

    posts_clean_path = os.path.join(PROCESSED_DIR, "posts_clean.csv")
    deleted_posts_path = os.path.join(PROCESSED_DIR, "deleted_posts.csv")
    outliers_flagged_path = os.path.join(PROCESSED_DIR, "outliers_flagged.csv")

    df_active.to_csv(posts_clean_path, index=False)
    df_deleted.to_csv(deleted_posts_path, index=False)
    df_outliers.to_csv(outliers_flagged_path, index=False)

    print(f"Saved Active Clean Posts ({len(df_active)} rows) to {posts_clean_path}")
    print(f"Saved Quarantined Deleted Posts ({len(df_deleted)} rows) to {deleted_posts_path}")
    print(f"Saved Viral Outliers Flagged ({len(df_outliers)} rows) to {outliers_flagged_path}")

    # Also sync backward compatibility CSVs
    df.to_csv(os.path.join(PROCESSED_DIR, "fanpulse_master_clean.csv"), index=False)
    df_active.to_csv(os.path.join(PROCESSED_DIR, "posts_active.csv"), index=False)
    df_deleted.to_csv(os.path.join(PROCESSED_DIR, "posts_deleted.csv"), index=False)

    # -------------------------------------------------------------
    # 11. Generate Markdown Data Quality Report
    # -------------------------------------------------------------
    dq_md_path = os.path.join(DOCS_DIR, "DATA_QUALITY_REPORT.md")
    with open(dq_md_path, "w") as f:
        f.write("# FanPulse: Data Quality & Governance Audit Report\n\n")
        f.write("**Author:** Lucky Sharma | **Role:** Data Analyst Assignment (HCL Tech)\n")
        f.write(f"**Audit Timestamp:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write("---\n\n")
        f.write("## 1. Executive Data Quality Overview\n\n")
        f.write(f"- **Raw Ingested Records:** {initial_count:,}\n")
        f.write(f"- **Unique Clean Active Posts (`posts_clean.csv`):** {len(df_active):,}\n")
        f.write(f"- **Quarantined Deleted Posts (`deleted_posts.csv`):** {len(df_deleted):,}\n")
        f.write(f"- **Viral Outliers Flagged (`outliers_flagged.csv`):** {num_outliers:,} ({num_outliers/len(df_active)*100:.2f}% of active)\n")
        f.write(f"- **Zero-Views Posts (Rate set to NULL):** {zero_views_total_count:,} ({zero_views_active_count} in active)\n\n")
        f.write("---\n\n")
        f.write("## 2. Issue-by-Issue Before & After Audit Log\n\n")
        f.write("| Issue Type | Description | Records Affected | Action Taken | Records Before | Records After |\n")
        f.write("|:---|:---|---:|:---|---:|---:|\n")
        for q in quality_logs:
            f.write(f"| **{q['issue_type']}** | {q['description']} | {q['records_affected']} | {q['action_taken']} | {q['records_before']} | {q['records_after']} |\n")
        f.write("\n---\n\n")
        f.write("## 3. Tukey's IQR Viral Outlier Detection Parameters\n\n")
        f.write(f"- **Q1 (25th percentile views):** {q1:,.0f}\n")
        f.write(f"- **Q3 (75th percentile views):** {q3:,.0f}\n")
        f.write(f"- **IQR (Q3 - Q1):** {iqr:,.0f}\n")
        f.write(f"- **Upper Threshold ($Q3 + 1.5 \\times IQR$):** **{outlier_upper_bound:,.0f} views**\n")
        f.write(f"- **Total Posts Exceeding Threshold:** {num_outliers:,}\n\n")
        f.write("---\n\n")
        f.write("## 4. Dual-Baseline KPI Scorecard\n\n")
        f.write("| Metric | With Viral Outliers (All Active) | Without Viral Outliers (Typical Baseline) | Viral Outliers Segment |\n")
        f.write("|:---|---:|---:|---:|\n")
        with_views = df_active[df_active['views'] > 0]
        no_out = df_active[(df_active['views'] > 0) & (df_active['is_viral_outlier'] == 0)]
        out_only = df_active[(df_active['views'] > 0) & (df_active['is_viral_outlier'] == 1)]
        f.write(f"| **Post Count** | {len(with_views):,} | {len(no_out):,} | {len(out_only):,} |\n")
        f.write(f"| **Total Views** | {with_views['views'].sum():,} | {no_out['views'].sum():,} | {out_only['views'].sum():,} |\n")
        f.write(f"| **Total Interactions** | {with_views['total_interactions'].sum():,} | {no_out['total_interactions'].sum():,} | {out_only['total_interactions'].sum():,} |\n")
        f.write(f"| **Mean Views / Post** | {with_views['views'].mean():,.0f} | {no_out['views'].mean():,.0f} | {out_only['views'].mean():,.0f} |\n")
        f.write(f"| **Mean Engagement Rate** | {with_views['engagement_rate'].mean():.4f}% | {no_out['engagement_rate'].mean():.4f}% | {out_only['engagement_rate'].mean():.4f}% |\n")
        f.write(f"| **Median Engagement Rate** | {with_views['engagement_rate'].median():.4f}% | {no_out['engagement_rate'].median():.4f}% | {out_only['engagement_rate'].median():.4f}% |\n")

    print(f"Saved Markdown Data Quality Report to {dq_md_path}")

    # -------------------------------------------------------------
    # 12. Update SQLite Database
    # -------------------------------------------------------------
    conn = sqlite3.connect(DB_PATH)
    df.to_sql("posts_cleaned", conn, if_exists="replace", index=False)
    df_active.to_sql("posts_active", conn, if_exists="replace", index=False)
    df_deleted.to_sql("posts_deleted", conn, if_exists="replace", index=False)
    df_outliers.to_sql("outliers_flagged", conn, if_exists="replace", index=False)
    df_log.to_sql("data_quality_log", conn, if_exists="replace", index=False)
    conn.commit()
    conn.close()
    print("Database updated with cleaned and quarantined tables.")

    print("\n" + "=" * 80)
    print("  CLEANING PIPELINE COMPLETED SUCCESSFULLY!")
    print("=" * 80)

if __name__ == "__main__":
    run_cleaning_pipeline()
