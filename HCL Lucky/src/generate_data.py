"""
FanPulse - Raw Dataset Generator
Author: Lucky Sharma
Role: Data Analyst Assignment (HCL Tech)
Domain: Sports & Entertainment Social Media Engagement Analysis

Generates a realistic seeded synthetic dataset (~5,000 posts over 12 months)
across platforms: YouTube, Instagram, X.
Content types: Match Highlights, Reel/Short, Behind the Scenes, Interview,
               Live Stream, Meme, Poll, Trailer.
"""

import os
import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

# Set deterministic random seed
SEED = 42
random.seed(SEED)
np.random.seed(SEED)

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "raw")
os.makedirs(OUTPUT_DIR, exist_ok=True)
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "fanpulse_raw_posts.csv")

NUM_POSTS = 5000
START_DATE = datetime(2025, 11, 27, 0, 0, 0)
END_DATE = datetime(2026, 11, 26, 23, 59, 59)
TOTAL_SECONDS = int((END_DATE - START_DATE).total_seconds())

PLATFORMS = ["YouTube", "Instagram", "X"]
PLATFORM_WEIGHTS = [0.32, 0.40, 0.28]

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
CONTENT_WEIGHTS = [0.18, 0.24, 0.12, 0.11, 0.08, 0.13, 0.06, 0.08]

SPORTS_TITLES = [
    "Unbelievable 90th minute stoppage time winner in El Clasico!",
    "Incredible hat-trick! Full Match Highlights & Post-Match Reaction",
    "Last-over thriller finish: 6 needed off 1 ball in the Grand Final",
    "Monster slam dunk from the free throw line in Game 7",
    "F1 Pole Lap on board: Heart-stopping precision in Monaco",
    "UFC Knockout of the Year contender - Slow Motion Replay",
    "Sensational 40-yard free kick curler into the top corner",
    "Super Over drama: Every ball, every boundary, pure adrenaline",
    "Golden Glove Masterclass: 11 saves in one single match",
    "Championship Celebration: Locker room champagne shower and trophy lift",
    "Inside the tunnel: Pre-match team talk with the Captain",
    "Tactical breakdown: How the pressing game dismantled the champions",
    "Mic'd up on the pitch: Hilarious banter with the referee",
    "Rookie sensation drops 45 points in playoff debut",
    "World Record broken! The fastest 100m sprint in modern history"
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
    "Exclusive 1-on-1: Discussing the controversial finale twist",
    "Celebrity speed quiz: 60 seconds to answer 20 fan questions",
    "Official Soundtrack release listening party - Track by track review",
    "First look at character posters for Phase 5",
    "Street interview challenge: How well do fans know their idols?",
    "Director's cut breakdown: Hidden easter eggs revealed"
]

HASHTAG_POOLS = {
    "Sports": ["#ElClasico", "#MatchDay", "#GameDay", "#ChampionsLeague", "#IPL2026", "#PremierLeague", "#NBAFinals", "#F1", "#GoalOfTheDay", "#SportsFan", "#Playoffs"],
    "Entertainment": ["#OfficialTrailer", "#BehindTheScenes", "#MovieNight", "#SeriesFinale", "#RedCarpet", "#ExclusiveInterview", "#LiveMusic", "#Bloopers", "#CinemaBuzz", "#PopCulture"],
    "General": ["#Viral", "#Trending", "#FanPulse", "#Highlights", "#MustWatch", "#Shorts", "#Reels"]
}

def generate_random_datetime():
    # Model natural posting cadence: higher density during evening peak (17:00-21:00) and weekend
    # Base random timestamp
    rand_secs = random.randint(0, TOTAL_SECONDS)
    dt = START_DATE + timedelta(seconds=rand_secs)
    
    # 60% chance to bias into strategic entertainment/sports peak windows (Thur-Sun, 16:00-22:00 or 12:00-14:00)
    if random.random() < 0.65:
        peak_days = [3, 4, 5, 6] # Thu, Fri, Sat, Sun
        target_day = random.choice(peak_days)
        current_day = dt.weekday()
        day_diff = (target_day - current_day) % 7
        dt = dt + timedelta(days=day_diff)
        
        # Peak hours
        peak_hours = [12, 13, 17, 18, 19, 20, 21]
        target_hour = random.choice(peak_hours)
        dt = dt.replace(hour=target_hour, minute=random.randint(0, 59), second=random.randint(0, 59))
        
        # Clamp to bounds
        if dt > END_DATE:
            dt = END_DATE - timedelta(minutes=random.randint(5, 120))
        if dt < START_DATE:
            dt = START_DATE + timedelta(minutes=random.randint(5, 120))
            
    return dt

def main():
    print(f"Generating {NUM_POSTS} synthetic posts for FanPulse project...")
    
    records = []
    
    # Base followers pool for channel/brand that grows organically from 750,000 to 1,250,000 over 12 months
    base_followers_start = 780000
    base_followers_growth_rate = 450000 / TOTAL_SECONDS

    for i in range(1, NUM_POSTS + 1):
        post_id = f"FP_{i:05d}"
        platform = np.random.choice(PLATFORMS, p=PLATFORM_WEIGHTS)
        content_type = np.random.choice(CONTENT_TYPES, p=CONTENT_WEIGHTS)
        
        posted_at = generate_random_datetime()
        elapsed_sec = max(0, int((posted_at - START_DATE).total_seconds()))
        followers_at_post = int(base_followers_start + (elapsed_sec * base_followers_growth_rate) + np.random.normal(0, 5000))
        followers_at_post = max(500000, followers_at_post)

        # Topic & title selection
        is_sports = (random.random() < 0.52)
        if is_sports:
            title_base = random.choice(SPORTS_TITLES)
            ht_category = "Sports"
        else:
            title_base = random.choice(ENTERTAINMENT_TITLES)
            ht_category = "Entertainment"
            
        # Customize title per content type
        if content_type == "Poll":
            title = f"[POLL] Who was the MVP? {title_base.split(':')[0]}"
        elif content_type == "Live Stream":
            title = f"[LIVE STREAM] {title_base}"
        elif content_type == "Reel/Short":
            title = f"[QUICK CLIP] {title_base[:55]}..."
        elif content_type == "Meme":
            title = f"No way they did this 😂 {title_base[:40]}"
        elif content_type == "Behind the Scenes":
            title = f"[BTS Exclusive] {title_base}"
        else:
            title = title_base

        # Hashtags
        selected_hts = random.sample(HASHTAG_POOLS[ht_category], k=random.randint(1, 3)) + \
                       random.sample(HASHTAG_POOLS["General"], k=random.randint(1, 2))
        hashtags = " ".join(selected_hts)

        # Edge Case 1: Deleted Posts (~3.5% rate)
        # Deleted posts happen due to copyright, embargo, moderation, or duplicate posts
        is_deleted = 1 if random.random() < 0.035 else 0

        # Edge Case 2: Zero Views (~1.4% rate of all posts)
        # Represents upload failures, video draft test, immediate unpublish
        is_zero_view = (random.random() < 0.014)

        if is_zero_view:
            views = 0
            likes = 0
            comments = 0
            shares = 0
            saves = 0
        else:
            # Edge Case 3: Viral Outlier (~2.6% rate)
            # A mega viral post generated by major global event (e.g. final match, Marvel trailer)
            is_viral = (random.random() < 0.026)
            
            if is_viral:
                # Viral posts: 400k to 3.5M views
                views = int(np.random.exponential(scale=650000) + 380000)
                views = min(views, 4200000)
            else:
                # Regular posts: Log-normal distribution with typical median ~22,000 views
                base_views = np.random.lognormal(mean=10.0, sigma=0.75)
                # Platform & Content type modifiers
                mult = 1.0
                if platform == "YouTube":
                    mult *= 1.25
                elif platform == "Instagram":
                    mult *= 1.10
                elif platform == "X":
                    mult *= 0.85

                if content_type in ["Match Highlights", "Trailer"]:
                    mult *= 1.45
                elif content_type in ["Reel/Short", "Meme"]:
                    mult *= 1.20
                elif content_type in ["Poll", "Interview"]:
                    mult *= 0.80

                views = int(base_views * mult + 1200)

            # Generate Engagement metrics with realistic platform & content type engagement distributions
            # Baseline engagement rates:
            # Reel/Short & Meme: higher likes & shares
            # Poll: high votes/comments, low saves
            # Match Highlights: high likes, high shares
            # Behind the scenes: high saves on Instagram
            
            # Base ratios relative to views:
            if content_type in ["Reel/Short", "Meme"]:
                base_like_rate = np.random.normal(0.055, 0.012)
                base_comment_rate = np.random.normal(0.007, 0.002)
                base_share_rate = np.random.normal(0.018, 0.005)
                base_save_rate = np.random.normal(0.015, 0.004)
            elif content_type in ["Match Highlights", "Trailer"]:
                base_like_rate = np.random.normal(0.048, 0.010)
                base_comment_rate = np.random.normal(0.008, 0.002)
                base_share_rate = np.random.normal(0.014, 0.004)
                base_save_rate = np.random.normal(0.009, 0.003)
            elif content_type == "Poll":
                base_like_rate = np.random.normal(0.022, 0.006)
                base_comment_rate = np.random.normal(0.028, 0.007) # Polls drive heavy comments
                base_share_rate = np.random.normal(0.005, 0.002)
                base_save_rate = np.random.normal(0.001, 0.0005)
            elif content_type == "Live Stream":
                base_like_rate = np.random.normal(0.038, 0.008)
                base_comment_rate = np.random.normal(0.016, 0.004)
                base_share_rate = np.random.normal(0.006, 0.002)
                base_save_rate = np.random.normal(0.004, 0.001)
            elif content_type == "Behind the Scenes":
                base_like_rate = np.random.normal(0.052, 0.011)
                base_comment_rate = np.random.normal(0.009, 0.002)
                base_share_rate = np.random.normal(0.011, 0.003)
                base_save_rate = np.random.normal(0.022, 0.006) # high saves for exclusive/aesthetic
            else: # Interview
                base_like_rate = np.random.normal(0.035, 0.008)
                base_comment_rate = np.random.normal(0.010, 0.003)
                base_share_rate = np.random.normal(0.008, 0.002)
                base_save_rate = np.random.normal(0.007, 0.002)

            # Platform adjustments
            if platform == "Instagram":
                base_like_rate *= 1.25
                base_save_rate *= 1.40
                base_share_rate *= 0.90
            elif platform == "X":
                base_share_rate *= 1.85  # Retweets/Reposts dominate X
                base_save_rate *= 0.20   # Bookmarks are lower
                base_like_rate *= 0.85
            elif platform == "YouTube":
                base_like_rate *= 1.05
                base_comment_rate *= 1.20
                base_save_rate *= 0.80   # Playlists/Watch Later

            # Add occasional post-level performance variance
            perf_noise = np.random.uniform(0.75, 1.35)
            
            # Ensure rates are strictly positive
            like_rate = max(0.005, base_like_rate * perf_noise)
            comment_rate = max(0.001, base_comment_rate * perf_noise)
            share_rate = max(0.001, base_share_rate * perf_noise)
            save_rate = max(0.0005, base_save_rate * perf_noise)

            likes = int(round(views * like_rate))
            comments = int(round(views * comment_rate))
            shares = int(round(views * share_rate))
            saves = int(round(views * save_rate))

            # Sanity caps: interactions cannot exceed total views
            total_interactions = likes + comments + shares + saves
            if total_interactions > views:
                scaling = (views * 0.4) / total_interactions
                likes = int(likes * scaling)
                comments = int(comments * scaling)
                shares = int(shares * scaling)
                saves = int(saves * scaling)

        records.append({
            "post_id": post_id,
            "platform": platform,
            "content_type": content_type,
            "title": title,
            "hashtags": hashtags,
            "posted_at": posted_at.strftime("%Y-%m-%d %H:%M:%S"),
            "views": views,
            "likes": likes,
            "comments": comments,
            "shares": shares,
            "saves": saves,
            "followers_at_post": followers_at_post,
            "is_deleted": is_deleted
        })

    df = pd.DataFrame(records)
    # Sort chronologically by posted_at
    df = df.sort_values("posted_at").reset_index(drop=True)
    
    # Save to data/raw/
    df.to_csv(OUTPUT_FILE, index=False)
    print(f"Successfully generated {len(df)} records saved to {OUTPUT_FILE}")
    print(f"Summary Statistics:")
    print(f"  - Total Posts: {len(df)}")
    print(f"  - Deleted Posts: {df['is_deleted'].sum()} ({df['is_deleted'].mean()*100:.2f}%)")
    print(f"  - Zero View Posts: {(df['views'] == 0).sum()} ({(df['views'] == 0).mean()*100:.2f}%)")
    print(f"  - Platforms: {df['platform'].value_counts().to_dict()}")
    print(f"  - Content Types: {df['content_type'].value_counts().to_dict()}")
    print(f"  - Views Range: Min={df['views'].min()}, Median={df['views'].median():.0f}, Mean={df['views'].mean():.0f}, Max={df['views'].max():,}")

if __name__ == "__main__":
    main()
