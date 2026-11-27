"""
FanPulse - Star Schema Diagram Visual Generator
Author: Lucky Sharma
Role: Data Analyst Assignment (HCL Tech)

Generates docs/diagrams/star_schema.png depicting:
- Central Fact Table: FACT_POSTS
- Dimension Tables: DIM_PLATFORM, DIM_CONTENT_TYPE, DIM_DATE, DIM_TIME
- Cardinalities, Primary Keys, Foreign Keys, and Measure attributes.
"""

import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIAGRAM_DIR = os.path.join(BASE_DIR, "docs", "diagrams")
os.makedirs(DIAGRAM_DIR, exist_ok=True)
OUTPUT_PNG = os.path.join(DIAGRAM_DIR, "star_schema.png")

def draw_table_card(ax, x, y, width, height, title, header_color, fields, border_color="#334155"):
    # Card Background
    card = patches.FancyBboxPatch(
        (x, y), width, height,
        boxstyle="round,pad=0.015,rounding_size=0.03",
        linewidth=1.5, edgecolor=border_color, facecolor="#0F172A", zorder=2
    )
    ax.add_patch(card)

    # Header Bar
    header_h = height * 0.16
    header_y = y + height - header_h
    header = patches.FancyBboxPatch(
        (x, header_y), width, header_h,
        boxstyle="round,pad=0.01,rounding_size=0.02",
        linewidth=0, facecolor=header_color, zorder=3
    )
    ax.add_patch(header)

    # Title text
    ax.text(
        x + width / 2, header_y + header_h / 2, title,
        color="#FFFFFF", fontsize=11, fontweight="bold",
        ha="center", va="center", zorder=4
    )

    # Field Items
    n_fields = len(fields)
    row_h = (height - header_h) / max(1, n_fields)
    for i, (col, dtype, is_key) in enumerate(fields):
        field_y = header_y - (i + 0.6) * row_h
        
        # Key badge or dot
        key_color = "#38BDF8" if is_key == "PK" else "#F43F5E" if is_key == "FK" else "#94A3B8"
        key_text = f"[{is_key}] " if is_key else "  "
        
        ax.text(
            x + 0.02, field_y, key_text,
            color=key_color, fontsize=8.5, fontweight="bold",
            va="center", zorder=4
        )
        ax.text(
            x + 0.08, field_y, col,
            color="#E2E8F0", fontsize=8.5, fontweight="semibold",
            va="center", zorder=4
        )
        ax.text(
            x + width - 0.02, field_y, dtype,
            color="#64748B", fontsize=8, style="italic",
            ha="right", va="center", zorder=4
        )

def main():
    fig, ax = plt.subplots(figsize=(14, 9), facecolor="#030712")
    ax.set_facecolor("#030712")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Title & Subtitle
    ax.text(0.5, 0.96, "FanPulse: Star Schema Analytical Data Model",
            color="#F8FAFC", fontsize=18, fontweight="bold", ha="center")
    ax.text(0.5, 0.93, "Author: Lucky Sharma | Domain: Sports & Entertainment Social Media Engagement Analysis",
            color="#94A3B8", fontsize=11, ha="center")

    # Central Fact Table (FACT_POSTS)
    fact_fields = [
        ("post_id", "VARCHAR(20)", "PK"),
        ("platform_id", "INT", "FK"),
        ("content_type_id", "INT", "FK"),
        ("date_key", "INT", "FK"),
        ("time_hour_key", "INT", "FK"),
        ("title", "VARCHAR(300)", ""),
        ("views", "BIGINT", ""),
        ("likes", "INT", ""),
        ("comments", "INT", ""),
        ("shares", "INT", ""),
        ("saves", "INT", ""),
        ("followers_at_post", "INT", ""),
        ("total_interactions", "INT", ""),
        ("engagement_rate", "DECIMAL(8,4)", ""),
        ("is_viral_outlier", "INT", ""),
        ("is_deleted", "INT", "")
    ]
    draw_table_card(ax, 0.36, 0.22, 0.28, 0.64, "FACT_POSTS (Active Fact)", "#1E3A8A", fact_fields, "#3B82F6")

    # Dimension 1: DIM_PLATFORM (Top-Left)
    plat_fields = [
        ("platform_id", "INT", "PK"),
        ("platform_name", "VARCHAR(50)", ""),
        ("platform_category", "VARCHAR(50)", ""),
        ("primary_interaction", "VARCHAR(50)", "")
    ]
    draw_table_card(ax, 0.05, 0.62, 0.24, 0.24, "DIM_PLATFORM", "#0D9488", plat_fields)

    # Dimension 2: DIM_CONTENT_TYPE (Bottom-Left)
    ct_fields = [
        ("content_type_id", "INT", "PK"),
        ("content_type_name", "VARCHAR(50)", ""),
        ("format_type", "VARCHAR(50)", ""),
        ("production_tier", "VARCHAR(50)", "")
    ]
    draw_table_card(ax, 0.05, 0.26, 0.24, 0.24, "DIM_CONTENT_TYPE", "#D97706", ct_fields)

    # Dimension 3: DIM_DATE (Top-Right)
    date_fields = [
        ("date_key", "INT", "PK"),
        ("full_date", "DATE", ""),
        ("calendar_year", "INT", ""),
        ("calendar_quarter", "INT", ""),
        ("month_name", "VARCHAR(20)", ""),
        ("year_month", "VARCHAR(7)", ""),
        ("day_name", "VARCHAR(15)", ""),
        ("is_weekend", "INT", "")
    ]
    draw_table_card(ax, 0.71, 0.54, 0.24, 0.32, "DIM_DATE", "#7C3AED", date_fields)

    # Dimension 4: DIM_TIME (Bottom-Right)
    time_fields = [
        ("time_hour_key", "INT", "PK"),
        ("hour_of_day", "INT", ""),
        ("day_part", "VARCHAR(20)", ""),
        ("time_band_label", "VARCHAR(30)", "")
    ]
    draw_table_card(ax, 0.71, 0.22, 0.24, 0.24, "DIM_TIME", "#DB2777", time_fields)

    # Draw Relationship Connectors (1 to Many)
    # DIM_PLATFORM -> FACT_POSTS
    ax.annotate("", xy=(0.36, 0.74), xytext=(0.29, 0.74),
                arrowprops=dict(arrowstyle="->", color="#38BDF8", lw=2))
    ax.text(0.30, 0.76, "1", color="#38BDF8", fontsize=10, fontweight="bold")
    ax.text(0.34, 0.76, "*", color="#38BDF8", fontsize=12, fontweight="bold")

    # DIM_CONTENT_TYPE -> FACT_POSTS
    ax.annotate("", xy=(0.36, 0.38), xytext=(0.29, 0.38),
                arrowprops=dict(arrowstyle="->", color="#F59E0B", lw=2))
    ax.text(0.30, 0.40, "1", color="#F59E0B", fontsize=10, fontweight="bold")
    ax.text(0.34, 0.40, "*", color="#F59E0B", fontsize=12, fontweight="bold")

    # DIM_DATE -> FACT_POSTS
    ax.annotate("", xy=(0.64, 0.70), xytext=(0.71, 0.70),
                arrowprops=dict(arrowstyle="->", color="#A855F7", lw=2))
    ax.text(0.69, 0.72, "1", color="#A855F7", fontsize=10, fontweight="bold")
    ax.text(0.65, 0.72, "*", color="#A855F7", fontsize=12, fontweight="bold")

    # DIM_TIME -> FACT_POSTS
    ax.annotate("", xy=(0.64, 0.34), xytext=(0.71, 0.34),
                arrowprops=dict(arrowstyle="->", color="#EC4899", lw=2))
    ax.text(0.69, 0.36, "1", color="#EC4899", fontsize=10, fontweight="bold")
    ax.text(0.65, 0.36, "*", color="#EC4899", fontsize=12, fontweight="bold")

    # Footer note
    ax.text(0.5, 0.04, "Star Schema Architecture: Optimized for analytical OLAP queries, Power BI DAX performance, and RDBMS execution.",
            color="#64748B", fontsize=10, ha="center")

    plt.tight_layout()
    plt.savefig(OUTPUT_PNG, dpi=300, facecolor=fig.get_facecolor(), edgecolor="none")
    plt.close()
    print(f"Star Schema Diagram successfully saved to {OUTPUT_PNG}")

if __name__ == "__main__":
    main()
