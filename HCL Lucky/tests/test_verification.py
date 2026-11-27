"""
FanPulse - Pytest Engagement Rate Verification Suite
Author: Lucky Sharma
Role: Data Analyst Assignment (HCL Tech)

Tests:
1. Compares hand-calculated engagement rate from tests/verify_10_posts.csv with pipeline output.
2. Verifies zero-views posts evaluate strictly to NULL (NaN).
3. Verifies deleted posts are quarantined into deleted_posts.csv.
4. Verifies viral outliers are accurately flagged in outliers_flagged.csv.
5. All 10 posts must match within 0.0001% precision.
"""

import os
import pytest
import numpy as np
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEST_CSV_PATH = os.path.join(BASE_DIR, "tests", "verify_10_posts.csv")
POSTS_CLEAN_PATH = os.path.join(BASE_DIR, "data", "processed", "posts_clean.csv")
DELETED_POSTS_PATH = os.path.join(BASE_DIR, "data", "processed", "deleted_posts.csv")
OUTLIERS_PATH = os.path.join(BASE_DIR, "data", "processed", "outliers_flagged.csv")

@pytest.fixture(scope="module")
def verification_data():
    df_expected = pd.read_csv(TEST_CSV_PATH)
    df_clean = pd.read_csv(POSTS_CLEAN_PATH)
    df_deleted = pd.read_csv(DELETED_POSTS_PATH)
    df_outliers = pd.read_csv(OUTLIERS_PATH)
    
    # Combined master lookup
    df_all = pd.concat([df_clean, df_deleted], ignore_index=True)
    return {
        "expected": df_expected,
        "clean": df_clean,
        "deleted": df_deleted,
        "outliers": df_outliers,
        "all": df_all
    }

def test_verification_sample_count(verification_data):
    """Verify that exactly 10 posts are defined in the test dataset."""
    assert len(verification_data["expected"]) == 10, "Expected exactly 10 verification records"

@pytest.mark.parametrize("index", range(10))
def test_individual_post_engagement_rate_match(verification_data, index):
    """
    Parametrized test for all 10 sample posts.
    Compares hand-calculated rate against pipeline output.
    """
    expected_row = verification_data["expected"].iloc[index]
    post_id = expected_row["post_id"]
    views = expected_row["views"]
    hand_rate = expected_row["hand_calculated_engagement_rate"]
    is_deleted = expected_row["is_deleted"]
    is_viral = expected_row["is_viral_outlier"]

    # Retrieve post from pipeline output
    all_posts = verification_data["all"]
    matching_posts = all_posts[all_posts["post_id"] == post_id]
    assert len(matching_posts) == 1, f"Post {post_id} not found in pipeline outputs!"
    pipe_row = matching_posts.iloc[0]
    pipe_rate = pipe_row["engagement_rate"]

    # 1. Zero views check
    if views == 0:
        assert pd.isna(pipe_rate), f"Post {post_id} has 0 views but pipeline produced rate {pipe_rate} instead of NULL"
        print(f"Verified Post {post_id}: Zero views correctly produced NULL/NaN rate.")
        return

    # 2. Positive views rate comparison (within 0.0001 precision)
    assert pd.notna(pipe_rate), f"Post {post_id} has views > 0 but rate is NaN"
    assert pd.notna(hand_rate), f"Hand calculated rate is missing for {post_id}"
    diff = abs(float(pipe_rate) - float(hand_rate))
    assert diff < 0.0001, f"Rate mismatch for {post_id}: Pipeline={pipe_rate:.4f}%, Hand={hand_rate:.4f}%, diff={diff}"

    # 3. Deleted post isolation check
    if is_deleted == 1:
        assert post_id in verification_data["deleted"]["post_id"].values, f"Deleted post {post_id} missing from deleted_posts.csv"
        assert post_id not in verification_data["clean"]["post_id"].values, f"Deleted post {post_id} leaked into posts_clean.csv"

    # 4. Viral outlier check
    if is_viral == 1:
        assert post_id in verification_data["outliers"]["post_id"].values, f"Viral outlier {post_id} missing from outliers_flagged.csv"
