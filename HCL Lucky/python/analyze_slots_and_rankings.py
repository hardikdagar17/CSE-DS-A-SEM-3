"""
FanPulse - Best Posting Timing & Content Type Ranking Analyzer
Author: Lucky Sharma
Role: Data Analyst Assignment (HCL Tech)

Calculates:
1. Best posting day and hour slots (ranked by MEDIAN engagement rate, minimum sample size >= 30 posts per slot).
2. Marginal best day of week (sample size >= 30).
3. Marginal best hour of day (sample size >= 30).
4. Content types ranked by MEDIAN engagement rate.
5. Saves all results as structured CSVs in data/processed/.
"""

import os
import pandas as pd
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POSTS_CLEAN_PATH = os.path.join(BASE_DIR, "data", "processed", "posts_clean.csv")
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")

def analyze():
    print("=" * 80)
    print("  FANPULSE: BEST POSTING SLOTS & CONTENT TYPE RANKINGS")
    print("  Constraint: Minimum sample size 30 posts per slot | Metric: Median ER")
    print("=" * 80)

    df = pd.read_csv(POSTS_CLEAN_PATH)
    # Filter for active posts with positive views
    active_valid = df[df['views'] > 0].copy()
    print(f"Analyzing {len(active_valid):,} active posts with positive views...")

    # -------------------------------------------------------------
    # 1. Best Posting Day + Hour Slots (Min sample size 30)
    # -------------------------------------------------------------
    slots_agg = active_valid.groupby(['day_of_week', 'day_name', 'hour_of_day']).agg(
        post_count=('post_id', 'count'),
        total_views=('views', 'sum'),
        total_interactions=('total_interactions', 'sum'),
        mean_views=('views', 'mean'),
        median_views=('views', 'median'),
        median_engagement_rate=('engagement_rate', 'median'),
        mean_engagement_rate=('engagement_rate', 'mean'),
        std_engagement_rate=('engagement_rate', 'std')
    ).reset_index()

    # Filter for minimum sample size 30 posts per slot
    valid_slots = slots_agg[slots_agg['post_count'] >= 30].copy()
    valid_slots = valid_slots.sort_values('median_engagement_rate', ascending=False).reset_index(drop=True)
    valid_slots['slot_rank_by_median'] = valid_slots.index + 1

    # Round figures
    valid_slots['median_engagement_rate'] = valid_slots['median_engagement_rate'].round(4)
    valid_slots['mean_engagement_rate'] = valid_slots['mean_engagement_rate'].round(4)
    valid_slots['std_engagement_rate'] = valid_slots['std_engagement_rate'].round(4)
    valid_slots['mean_views'] = valid_slots['mean_views'].round(0)

    slots_csv_path = os.path.join(PROCESSED_DIR, "best_posting_day_hour_slots.csv")
    valid_slots.to_csv(slots_csv_path, index=False)
    print(f"\n[1] Saved Best Posting Slots (N >= 30) to {slots_csv_path}")
    print(valid_slots[['slot_rank_by_median', 'day_name', 'hour_of_day', 'post_count', 'median_engagement_rate', 'mean_engagement_rate']].head(10).to_string(index=False))

    # -------------------------------------------------------------
    # 2. Marginal Best Posting Day of Week (Sample size >= 30)
    # -------------------------------------------------------------
    day_agg = active_valid.groupby(['day_of_week', 'day_name']).agg(
        post_count=('post_id', 'count'),
        total_views=('views', 'sum'),
        total_interactions=('total_interactions', 'sum'),
        mean_views=('views', 'mean'),
        median_views=('views', 'median'),
        median_engagement_rate=('engagement_rate', 'median'),
        mean_engagement_rate=('engagement_rate', 'mean')
    ).reset_index()

    day_agg = day_agg[day_agg['post_count'] >= 30].sort_values('median_engagement_rate', ascending=False).reset_index(drop=True)
    day_agg['day_rank_by_median'] = day_agg.index + 1
    day_agg['median_engagement_rate'] = day_agg['median_engagement_rate'].round(4)
    day_agg['mean_engagement_rate'] = day_agg['mean_engagement_rate'].round(4)
    day_agg['mean_views'] = day_agg['mean_views'].round(0)

    day_csv_path = os.path.join(PROCESSED_DIR, "best_posting_day.csv")
    day_agg.to_csv(day_csv_path, index=False)
    print(f"\n[2] Saved Marginal Best Day of Week to {day_csv_path}")
    print(day_agg[['day_rank_by_median', 'day_name', 'post_count', 'total_views', 'median_engagement_rate', 'mean_engagement_rate']].to_string(index=False))

    # -------------------------------------------------------------
    # 3. Marginal Best Posting Hour of Day (Sample size >= 30)
    # -------------------------------------------------------------
    hour_agg = active_valid.groupby('hour_of_day').agg(
        post_count=('post_id', 'count'),
        total_views=('views', 'sum'),
        total_interactions=('total_interactions', 'sum'),
        mean_views=('views', 'mean'),
        median_views=('views', 'median'),
        median_engagement_rate=('engagement_rate', 'median'),
        mean_engagement_rate=('engagement_rate', 'mean')
    ).reset_index()

    hour_agg = hour_agg[hour_agg['post_count'] >= 30].sort_values('median_engagement_rate', ascending=False).reset_index(drop=True)
    hour_agg['hour_rank_by_median'] = hour_agg.index + 1
    hour_agg['median_engagement_rate'] = hour_agg['median_engagement_rate'].round(4)
    hour_agg['mean_engagement_rate'] = hour_agg['mean_engagement_rate'].round(4)
    hour_agg['mean_views'] = hour_agg['mean_views'].round(0)

    hour_csv_path = os.path.join(PROCESSED_DIR, "best_posting_hour.csv")
    hour_agg.to_csv(hour_csv_path, index=False)
    print(f"\n[3] Saved Marginal Best Hour of Day to {hour_csv_path}")
    print(hour_agg[['hour_rank_by_median', 'hour_of_day', 'post_count', 'median_engagement_rate', 'mean_engagement_rate']].head(10).to_string(index=False))

    # -------------------------------------------------------------
    # 4. Content Types Ranked on Median Engagement Rate
    # -------------------------------------------------------------
    content_agg = active_valid.groupby('content_type').agg(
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

    content_agg = content_agg.sort_values('median_engagement_rate', ascending=False).reset_index(drop=True)
    content_agg['rank_by_median'] = content_agg.index + 1
    content_agg['median_engagement_rate'] = content_agg['median_engagement_rate'].round(4)
    content_agg['mean_engagement_rate'] = content_agg['mean_engagement_rate'].round(4)
    content_agg['std_engagement_rate'] = content_agg['std_engagement_rate'].round(4)
    content_agg['iqr_engagement_rate'] = content_agg['iqr_engagement_rate'].round(4)
    content_agg['mean_views'] = content_agg['mean_views'].round(0)

    content_csv_path = os.path.join(PROCESSED_DIR, "content_type_ranking.csv")
    content_agg.to_csv(content_csv_path, index=False)
    print(f"\n[4] Saved Official Content Type Ranking to {content_csv_path}")
    print(content_agg[['rank_by_median', 'content_type', 'post_count', 'total_views', 'median_views', 'median_engagement_rate', 'mean_engagement_rate']].to_string(index=False))

    print("\n" + "=" * 80)
    print("  ALL TIMING & CONTENT RANKINGS GENERATED AND SAVED SUCCESSFULLY")
    print("=" * 80)

if __name__ == "__main__":
    analyze()
