"""
FanPulse - Master Pipeline Automation Script
Author: Lucky Sharma | Assignment: HCL Tech Data Analyst

Executes the entire end-to-end data pipeline:
1. python/cleaning.py
2. python/analyze_slots_and_rankings.py
3. python/export_power_bi_star_schema.py
4. pytest tests/test_verification.py
5. src/verify_all.py
"""

import sys
import subprocess

def run_step(cmd_list, desc):
    print(f"\n>>> Running: {desc}...")
    res = subprocess.run(cmd_list, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"FAILED: {desc}")
        print(res.stderr or res.stdout)
        sys.exit(res.returncode)
    else:
        print(f"COMPLETED: {desc}")

def main():
    py = sys.executable
    print("=" * 80)
    print("  FANPULSE END-TO-END PIPELINE EXECUTION")
    print("=" * 80)

    run_step([py, "python/cleaning.py"], "Data Cleaning & Quality Logging")
    run_step([py, "python/analyze_slots_and_rankings.py"], "Best Slots & Content Ranking")
    run_step([py, "python/export_power_bi_star_schema.py"], "Star Schema Generation & SQLite Sync")
    run_step([py, "-m", "pytest", "tests/test_verification.py"], "Pytest 10-Post Formula Verification")
    run_step([py, "src/verify_all.py"], "Acceptance Criteria Verification")

    print("\n" + "=" * 80)
    print("  ALL PIPELINE STEPS AND TESTS COMPLETED WITH 100% SUCCESS")
    print("=" * 80)

if __name__ == "__main__":
    main()
