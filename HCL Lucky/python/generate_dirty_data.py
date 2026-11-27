"""
FanPulse - Raw Dataset Generator with Injected Data Quality Issues (Dirt)
Author: Lucky Sharma
Assignment: HCL Tech Data Analyst Assignment
Domain: Sports & Entertainment Social Media Engagement Analysis

Injects realistic data quality issues:
1. Zero views posts
2. Deleted posts (is_deleted = 1, 'true', 'TRUE')
3. Duplicate post_ids / duplicate rows
4. Missing values (nulls in views, titles, interactions, followers)
5. Negative counts & inconsistent counts (interactions > views)
6. Mixed date formats (ISO, US slashes, EU slashes, ISO-T, AM/PM strings)
7. Inconsistent text casing and trailing whitespace in platform and content_type
8. Viral outliers on views (350k to 4.5M views)
"""

import os
import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

SEED = 42
random.seed(SEED)
np.random.seed(SEED)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
os.makedirs(RAW_DIR, exist_ok=True)
RAW_FILE = os.path.join(RAW_DIR, "fanpulse_raw_posts.csv")

NUM_BASE_POSTS = 5150
START_DATE = datetime(2025, 11, 27, 0, 0, 0)
END_DATE = datetime(2026, 11, 26, 23, 59, 59)
TOTAL_SECONDS = int((END_DATE - START_DATE).total_seconds())

PLATFORMS = ["YouTube", "Instagram", "X"]
CONTENT_TYPES = [
    "Match Highlights",
    "Reel/Short",
    "Behind the Scenes",
    "Interview",
    "Live Stream",
    "Meme",
    "Poll",
    "Trailer"
]

SPORTS_TITLES = [
    "Unbelievable 90th minute stoppage time winner in El Clasico!",
    "Incredible hat-trick! Full Match Highlights & Post-Match Reaction",
    "Last-over thriller finish: 6 needed off 1 ball in the Grand Final",
    "Monster slam dunk from the free throw line in Game 7",
    "F1 Pole Lap on board: Heart-stopping precision in Monaco",
    "UFC Knockout of the Year contender - Slow Motion Replay",
    "Sensational 40-yard free kick curler into the top corner",
    "Golden Glove Masterclass: 11 saves in one single match",
    "Championship Celebration: Locker room champagne shower and trophy lift",
    "Inside the tunnel: Pre-match team talk with the Captain"
]

ENTERTAINMENT_TITLES = [
    "Official Teaser Trailer: The blockbuster sequel everyone was waiting for",
    "Exclusive Red Carpet interviews from the World Premiere",
    "Cast bloopers and hilarious outtakes from Season Finale",
    "Live acoustic performance: Stripped-down version of the global hit",
    "Behind the scenes of that jaw-dropping CGI stadium sequence",
    "Fan Q&A Live: Answering your wildest theories and spoilers",
    "When the script gets thrown out: 5 legendary unscripted moments",
    "World Tour Announcement & Official Ticket Presale Details",
    "Rating the funniest fan memes about Episode 4",
    "Exclusive 1-on-1: Discussing the controversial finale twist"
]

def format_dirty_date(dt, dirt_type):
    if dirt_type == 0: # Standard ISO
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    elif dirt_type == 1: # ISO with T
        return dt.strftime("%Y-%m-%dT%H:%M:%S")
    elif dirt_type == 2: # US Slash format MM/DD/YYYY HH:MM:SS
        return dt.strftime("%m/%d/%Y %H:%M:%S")
    elif dirt_type == 3: # Dash with 12-hour AM/PM
        return dt.strftime("%Y-%m-%d %I:%M:%S %p")
    elif dirt_type == 4: # Short date format YYYY/MM/DD HH:MM
        return dt.strftime("%Y/%m/%d %H:%M")
    else:
        return dt.strftime("%d-%m-%Y %H:%M:%S")

def make_dirty_platform(p):
    r = random.random()
    if r < 0.05:
        return p.lower()
    elif r < 0.10:
        return p.upper()
    elif r < 0.15:
        return f"  {p} "
    elif r < 0.17 and p == "X":
        return "Twitter" # Alias for X
    return p

def make_dirty_content_type(ct):
    r = random.random()
    if r < 0.05:
        return ct.lower()
    elif r < 0.10:
        return ct.upper()
    elif r < 0.15:
        return f" {ct}  "
    elif r < 0.17 and ct == "Reel/Short":
        return "reels"
    return ct

def main():
    print(f"Generating dirty raw dataset with {NUM_BASE_POSTS} base records...")
    records = []
    
    base_followers_start = 780000
    growth_rate = 450000 / TOTAL_SECONDS

    for i in range(1, NUM_BASE_POSTS + 1):
        post_id = f"FP_{i:05d}"
        platform = np.random.choice(PLATFORMS, p=[0.32, 0.40, 0.28])
        content_type = np.random.choice(CONTENT_TYPES, p=[0.18, 0.24, 0.12, 0.11, 0.08, 0.13, 0.06, 0.08])

        # Generate timestamp with realistic weekend/evening distribution
        rand_secs = random.randint(0, TOTAL_SECONDS)
        posted_at_dt = START_DATE + timedelta(seconds=rand_secs)
        if random.random() < 0.65:
            # Bias toward Thu-Sun and evening hours
            target_day = random.choice([3, 4, 5, 6])
            day_diff = (target_day - posted_at_dt.weekday()) % 7
            posted_at_dt = posted_at_dt + timedelta(days=day_diff)
            target_hour = random.choice([10, 12, 13, 16, 17, 18, 19, 20, 21, 23, 0])
            posted_at_dt = posted_at_dt.replace(hour=target_hour, minute=random.randint(0, 59), second=random.randint(0, 59))
            if posted_at_dt > END_DATE:
                posted_at_dt = END_DATE - timedelta(hours=random.randint(1, 48))

        # Injected Dirt: Mixed date format (12% of rows)
        if random.random() < 0.12:
            dirt_date_type = random.randint(1, 5)
            posted_at_str = format_dirty_date(posted_at_dt, dirt_date_type)
        else:
            posted_at_str = posted_at_dt.strftime("%Y-%m-%d %H:%M:%S")

        elapsed_sec = max(0, int((posted_at_dt - START_DATE).total_seconds()))
        followers_at_post = int(base_followers_start + (elapsed_sec * growth_rate) + np.random.normal(0, 5000))

        title = random.choice(SPORTS_TITLES) if random.random() < 0.5 else random.choice(ENTERTAINMENT_TITLES)
        hashtags = "#FanPulse #Sports #Entertainment #Viral"

        # Edge Case 1: Deleted Posts (~3.5%)
        # Injected dirt: string casing like "True", "TRUE", 1, 0
        del_rand = random.random()
        if del_rand < 0.02:
            is_deleted = "TRUE"
        elif del_rand < 0.035:
            is_deleted = 1
        elif del_rand < 0.04:
            is_deleted = "false"
        else:
            is_deleted = 0

        # Edge Case 2: Zero views (~1.4%)
        is_zero_view = (random.random() < 0.014)

        if is_zero_view:
            views = 0
            likes = 0
            comments = 0
            shares = 0
            saves = 0
        else:
            # Edge Case 3: Viral Outlier (~3.0%)
            is_viral = (random.random() < 0.030)
            if is_viral:
                views = int(np.random.exponential(scale=650000) + 380000)
                views = min(views, 4200000)
            else:
                views = int(np.random.lognormal(mean=10.1, sigma=0.72) + 1200)

            # Interactions baseline
            likes = int(round(views * np.random.uniform(0.04, 0.08)))
            comments = int(round(views * np.random.uniform(0.005, 0.018)))
            shares = int(round(views * np.random.uniform(0.008, 0.025)))
            saves = int(round(views * np.random.uniform(0.004, 0.022)))

        # Injected Dirt: Missing Values (null views, likes, or followers) (~1.0%)
        if random.random() < 0.010:
            views = np.nan
        elif random.random() < 0.008:
            likes = np.nan
        elif random.random() < 0.006:
            followers_at_post = np.nan
        elif random.random() < 0.008:
            title = None

        # Injected Dirt: Negative Counts (~0.8%)
        if random.random() < 0.004:
            likes = -abs(int(likes)) if pd.notna(likes) else -50
        elif random.random() < 0.004:
            comments = -abs(int(comments)) if pd.notna(comments) else -10
        elif random.random() < 0.003:
            views = -abs(int(views)) if pd.notna(views) else -500

        # Injected Dirt: Inconsistent Counts (interactions > views) (~0.8%)
        if pd.notna(views) and views > 0 and random.random() < 0.008:
            likes = int(views * 2.5) # Corrupted likes exceeding views

        # Injected Dirt: Inconsistent platform / content_type casing
        dirty_platform = make_dirty_platform(platform)
        dirty_content_type = make_dirty_content_type(content_type)

        records.append({
            "post_id": post_id,
            "platform": dirty_platform,
            "content_type": dirty_content_type,
            "title": title,
            "hashtags": hashtags,
            "posted_at": posted_at_str,
            "views": views,
            "likes": likes,
            "comments": comments,
            "shares": shares,
            "saves": saves,
            "followers_at_post": followers_at_post,
            "is_deleted": is_deleted
        })

    # Injected Dirt: Add exact and ID duplicate rows (~50 rows)
    dup_indices = random.sample(range(len(records)), 40)
    for idx in dup_indices:
        records.append(dict(records[idx])) # Exact duplicate

    # Add 10 duplicate IDs with slightly different metrics
    for idx in random.sample(range(len(records)), 10):
        dup_row = dict(records[idx])
        dup_row["views"] = int(dup_row["views"]) + 100 if pd.notna(dup_row["views"]) else 1000
        records.append(dup_row)

    df_dirty = pd.DataFrame(records)
    # Shuffle slightly so duplicates aren't all at the end
    df_dirty = df_dirty.sample(frac=1.0, random_state=SEED).reset_index(drop=True)

    df_dirty.to_csv(RAW_FILE, index=False)
    print(f"Generated {len(df_dirty)} dirty records saved to {RAW_FILE}")
    print("Injected dirt summary:")
    print(f"  - Total rows: {len(df_dirty)}")
    print(f"  - Duplicate post_ids: {df_dirty['post_id'].duplicated().sum()}")
    print(f"  - Missing views: {df_dirty['views'].isna().sum()}")
    print(f"  - Negative views/likes/comments: {((df_dirty['views'] < 0) | (df_dirty['likes'] < 0) | (df_dirty['comments'] < 0)).sum()}")
    print(f"  - Inconsistent counts (likes > views): {((df_dirty['likes'] > df_dirty['views']) & (df_dirty['views'] > 0)).sum()}")

if __name__ == "__main__":
    main()
