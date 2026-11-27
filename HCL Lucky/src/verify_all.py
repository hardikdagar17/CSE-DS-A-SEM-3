"""
FanPulse - End-to-End Acceptance Criteria & Quality Verification
Author: Lucky Sharma
Role: Data Analyst Assignment (HCL Tech)
Domain: Sports & Entertainment Social Media Engagement Analysis

Asserts and validates:
1. Engagement rate formula is documented and correct (verified on 10 posts).
2. Best posting day and hour found.
3. Top content types ranked on MEDIAN rate.
4. Edge cases handled: zero views (NULL rate), deleted posts (separate table), viral outliers (IQR method).
"""

import os
import json
import sqlite3
import pandas as pd
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "fanpulse.db")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")

def verify():
    print("=" * 80)
    print("  FANPULSE END-TO-END ACCEPTANCE CRITERIA VERIFICATION")
    print("=" * 80)

    conn = sqlite3.connect(DB_PATH)

    # -------------------------------------------------------------
    # CRITERIA 1: Engagement rate formula documented and verified on 10 posts
    # -------------------------------------------------------------
    print("\n[CHECK 1] Verifying Acceptance Criteria 1: Engagement Rate Formula on 10 Posts...")
    df_v10 = pd.read_sql_query("SELECT * FROM verification_sample_10 ORDER BY sample_index ASC", conn)
    assert len(df_v10) == 10, f"Expected 10 sample posts, got {len(df_v10)}"

    for idx, r in df_v10.iterrows():
        views = r['views']
        interactions = r['likes'] + r['comments'] + r['shares'] + r['saves']
        pipe_rate = r['pipeline_engagement_rate']

        if views == 0:
            assert pd.isna(pipe_rate), f"Post {r['post_id']} has 0 views but engagement_rate is not NULL ({pipe_rate})"
            print(f"  - Sample {r['sample_index']} ({r['post_id']}): 0 views -> Engagement Rate is NULL [PASS]")
        else:
            expected_rate = round((interactions / views) * 100.0, 4)
            assert abs(expected_rate - pipe_rate) < 0.0001, f"Post {r['post_id']} rate mismatch: expected {expected_rate}, got {pipe_rate}"
            print(f"  - Sample {r['sample_index']} ({r['post_id']}): ({interactions}/{views})*100 = {pipe_rate:.4f}% [PASS]")

    print(">>> CRITERIA 1 VERIFIED: Formula is mathematically documented and 10/10 posts validated <<<\n")

    # -------------------------------------------------------------
    # CRITERIA 2: Best posting day and hour found
    # -------------------------------------------------------------
    print("[CHECK 2] Verifying Acceptance Criteria 2: Best Posting Day and Hour...")
    # Best specific day+hour window
    best_window = pd.read_sql_query("""
        SELECT day_name, hour_of_day, median_engagement_rate, post_count
        FROM day_hour_performance
        WHERE post_count >= 5
        ORDER BY median_engagement_rate DESC
        LIMIT 1;
    """, conn).iloc[0]

    # Best day overall
    best_day = pd.read_sql_query("""
        SELECT day_name, AVG(engagement_rate) as mean_er
        FROM posts_active
        WHERE views > 0
        GROUP BY day_name
        ORDER BY mean_er DESC
        LIMIT 1;
    """, conn).iloc[0]

    # Best hour overall
    best_hour = pd.read_sql_query("""
        SELECT hour_of_day, AVG(engagement_rate) as mean_er
        FROM posts_active
        WHERE views > 0
        GROUP BY hour_of_day
        ORDER BY mean_er DESC
        LIMIT 1;
    """, conn).iloc[0]

    print(f"  - Best Specific Window: {best_window['day_name']} at {best_window['hour_of_day']}:00 (Median ER: {best_window['median_engagement_rate']:.2f}%)")
    print(f"  - Best Overall Day:     {best_day['day_name']} (Mean ER: {best_day['mean_er']:.2f}%)")
    print(f"  - Best Overall Hour:    {int(best_hour['hour_of_day'])}:00 (Mean ER: {best_hour['mean_er']:.2f}%)")
    assert best_window['median_engagement_rate'] > 10.0
    print(">>> CRITERIA 2 VERIFIED: Optimal posting windows identified with multi-tier granular analysis <<<\n")

    # -------------------------------------------------------------
    # CRITERIA 3: Top content types ranked on MEDIAN rate
    # -------------------------------------------------------------
    print("[CHECK 3] Verifying Acceptance Criteria 3: Top Content Types Ranked on MEDIAN Rate...")
    df_ranking = pd.read_sql_query("SELECT * FROM content_type_ranking ORDER BY rank_by_median ASC", conn)
    assert len(df_ranking) == 8, f"Expected 8 content types, got {len(df_ranking)}"

    # Assert descending order of median engagement rate
    medians = df_ranking['median_engagement_rate'].tolist()
    assert medians == sorted(medians, reverse=True), "Content types are not sorted in descending order of median engagement rate!"

    for idx, r in df_ranking.iterrows():
        print(f"  - Rank {r['rank_by_median']}: {r['content_type']:<18} | Median ER: {r['median_engagement_rate']:.4f}% | Mean ER: {r['mean_engagement_rate']:.4f}%")

    print(">>> CRITERIA 3 VERIFIED: Content types ranked strictly on MEDIAN rate to prevent viral distortion <<<\n")

    # -------------------------------------------------------------
    # EDGE CASES: Zero Views, Deleted Posts, Outlier Viral Posts
    # -------------------------------------------------------------
    print("[CHECK 4] Verifying Business Rules & Edge Cases...")

    # Rule A: Zero views
    zero_view_count = pd.read_sql_query("SELECT COUNT(*) FROM posts_cleaned WHERE views = 0", conn).iloc[0, 0]
    zero_view_nulls = pd.read_sql_query("SELECT COUNT(*) FROM posts_cleaned WHERE views = 0 AND engagement_rate IS NULL", conn).iloc[0, 0]
    assert zero_view_count > 0, "Zero-view posts must exist in dataset"
    assert zero_view_count == zero_view_nulls, "All zero-view posts must have NULL engagement rate"
    print(f"  - Zero views edge case: {zero_view_count} posts identified, 100% have NULL rate [PASS]")

    # Rule B: Deleted posts
    deleted_table_count = pd.read_sql_query("SELECT COUNT(*) FROM posts_deleted", conn).iloc[0, 0]
    active_deleted_leak = pd.read_sql_query("SELECT COUNT(*) FROM posts_active WHERE is_deleted = 1", conn).iloc[0, 0]
    assert deleted_table_count > 0, "Deleted posts must exist in posts_deleted"
    assert active_deleted_leak == 0, "No deleted posts should exist in posts_active"
    print(f"  - Deleted posts edge case: {deleted_table_count} posts isolated in posts_deleted, 0 leaked into posts_active [PASS]")

    # Rule C: Viral outliers via IQR method
    outlier_count = pd.read_sql_query("SELECT COUNT(*) FROM posts_active WHERE is_viral_outlier = 1", conn).iloc[0, 0]
    assert outlier_count > 0, "Viral outliers must be flagged"
    
    # Verify IQR threshold logic
    views_active = pd.read_sql_query("SELECT views FROM posts_active WHERE views > 0", conn)['views']
    q1 = views_active.quantile(0.25)
    q3 = views_active.quantile(0.75)
    iqr = q3 - q1
    upper_bound = q3 + (1.5 * iqr)
    
    false_positives = pd.read_sql_query(f"SELECT COUNT(*) FROM posts_active WHERE is_viral_outlier = 1 AND views <= {upper_bound}", conn).iloc[0, 0]
    false_negatives = pd.read_sql_query(f"SELECT COUNT(*) FROM posts_active WHERE is_viral_outlier = 0 AND views > {upper_bound}", conn).iloc[0, 0]
    assert false_positives == 0, "Found viral outliers below upper IQR threshold"
    assert false_negatives == 0, "Found unflagged posts above upper IQR threshold"
    print(f"  - Viral outliers edge case: {outlier_count} posts accurately flagged via IQR (Threshold: {upper_bound:.0f} views) [PASS]")

    conn.close()

    print("\n" + "=" * 80)
    print("  ALL 3 ACCEPTANCE CRITERIA AND ALL EDGE CASE RULES PASSED 100%!")
    print("=" * 80)

if __name__ == "__main__":
    verify()
