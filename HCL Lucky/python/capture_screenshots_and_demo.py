"""
FanPulse - Playwright Automated Screenshot and Demo Video Recorder
Author: Lucky Sharma | Assignment: HCL Tech Data Analyst

Captures:
- 01_full_dashboard_overview.png
- 02_platform_filtered_instagram.png
- 03_outlier_toggle_without.png
- 04_drilldown_content_types.png
- 05_drilldown_post_level.png
- 06_heatmap_and_top_posts.png
- docs/demo/dashboard_demo.webm
"""

import os
import time
import subprocess
import shutil
from playwright.sync_api import sync_playwright

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCREENSHOTS_DIR = os.path.join(BASE_DIR, "docs", "screenshots")
DEMO_DIR = os.path.join(BASE_DIR, "docs", "demo")
TEMP_VIDEO_DIR = os.path.join(DEMO_DIR, "temp_video")
FINAL_VIDEO_PATH = os.path.join(DEMO_DIR, "dashboard_demo.webm")

os.makedirs(SCREENSHOTS_DIR, exist_ok=True)
os.makedirs(DEMO_DIR, exist_ok=True)
os.makedirs(TEMP_VIDEO_DIR, exist_ok=True)

def main():
    print("=" * 80)
    print("  FANPULSE: STARTING SCREENSHOT & VIDEO CAPTURE ENGINE")
    print("=" * 80)

    python_exe = "C:\\Users\\Hardik Dagar\\AppData\\Local\\Python\\bin\\python.exe"
    app_path = os.path.join(BASE_DIR, "app.py")
    
    server_process = subprocess.Popen([python_exe, app_path], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    print(f"Started Flask app (PID: {server_process.pid}) on http://127.0.0.1:5000")
    time.sleep(2.5)

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(
                viewport={"width": 1440, "height": 950},
                record_video_dir=TEMP_VIDEO_DIR,
                record_video_size={"width": 1440, "height": 950}
            )
            page = context.new_page()

            print("Navigating to http://127.0.0.1:5000/...")
            page.goto("http://127.0.0.1:5000/", wait_until="networkidle")
            page.wait_for_timeout(2000)

            # ---------------------------------------------------------
            # Screenshot 1: Full Dashboard Overview
            # ---------------------------------------------------------
            path_01 = os.path.join(SCREENSHOTS_DIR, "01_full_dashboard_overview.png")
            page.screenshot(path=path_01, full_page=True)
            print(f"Captured: {path_01}")

            # ---------------------------------------------------------
            # Screenshot 2: Filtered by Platform (Instagram)
            # ---------------------------------------------------------
            page.evaluate("setPlatform('Instagram')")
            page.wait_for_timeout(1200)
            path_02 = os.path.join(SCREENSHOTS_DIR, "02_platform_filtered_instagram.png")
            page.screenshot(path=path_02, full_page=True)
            print(f"Captured: {path_02}")

            # ---------------------------------------------------------
            # Screenshot 3: Outlier Toggle (Without Outliers)
            # ---------------------------------------------------------
            page.evaluate("setOutliers(false)")
            page.wait_for_timeout(1200)
            path_03 = os.path.join(SCREENSHOTS_DIR, "03_outlier_toggle_without.png")
            page.screenshot(path=path_03, full_page=True)
            print(f"Captured: {path_03}")

            # Reset Outliers & Platform to All
            page.evaluate("setOutliers(true)")
            page.evaluate("setPlatform('All')")
            page.wait_for_timeout(1000)

            # ---------------------------------------------------------
            # Screenshot 4: Drill-Down to Content Types (Level 2)
            # ---------------------------------------------------------
            page.evaluate("drillToPlatform('Instagram')")
            page.wait_for_timeout(1200)
            path_04 = os.path.join(SCREENSHOTS_DIR, "04_drilldown_content_types.png")
            page.screenshot(path=path_04, full_page=True)
            print(f"Captured: {path_04}")

            # ---------------------------------------------------------
            # Screenshot 5: Drill-Down to Individual Posts (Level 3)
            # ---------------------------------------------------------
            page.evaluate("drillToContentType('Reel/Short')")
            page.wait_for_timeout(1200)
            path_05 = os.path.join(SCREENSHOTS_DIR, "05_drilldown_post_level.png")
            page.screenshot(path=path_05, full_page=True)
            print(f"Captured: {path_05}")

            # Reset drilldown
            page.evaluate("resetDrillDown()")
            page.wait_for_timeout(1000)

            # ---------------------------------------------------------
            # Screenshot 6: Heatmap Matrix & Top Posts Table View
            # ---------------------------------------------------------
            page.evaluate("window.scrollTo(0, 680)")
            page.wait_for_timeout(1500)
            path_06 = os.path.join(SCREENSHOTS_DIR, "06_heatmap_and_top_posts.png")
            page.screenshot(path=path_06, full_page=False)
            print(f"Captured: {path_06}")

            # Extra demo interactions for the video
            page.evaluate("window.scrollTo(0, 0)")
            page.wait_for_timeout(800)
            page.evaluate("setPlatform('YouTube')")
            page.wait_for_timeout(1200)
            page.evaluate("window.scrollTo(0, 500)")
            page.wait_for_timeout(1200)
            page.evaluate("window.scrollTo(0, 0)")
            page.evaluate("setPlatform('All')")
            page.wait_for_timeout(1000)

            page.close()
            context.close()
            browser.close()

        # Locate recorded video and rename
        video_files = [f for f in os.listdir(TEMP_VIDEO_DIR) if f.endswith(".webm")]
        if video_files:
            latest_video = os.path.join(TEMP_VIDEO_DIR, video_files[0])
            if os.path.exists(FINAL_VIDEO_PATH):
                os.remove(FINAL_VIDEO_PATH)
            shutil.move(latest_video, FINAL_VIDEO_PATH)
            print(f"\nDemo video recorded successfully: {FINAL_VIDEO_PATH}")
        shutil.rmtree(TEMP_VIDEO_DIR, ignore_errors=True)

    finally:
        server_process.terminate()
        server_process.wait()
        print("Flask web server stopped.")

    print("\n" + "=" * 80)
    print("  ALL 6 SCREENSHOTS AND DEMO VIDEO GENERATED SUCCESSFULLY!")
    print("=" * 80)

if __name__ == "__main__":
    main()
