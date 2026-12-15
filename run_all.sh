#!/usr/bin/env bash
# Rebuilds every dataset, chart and report from scratch.
set -e
python data/generate_data.py
python lessons/lesson_03_cleaning.py
python lessons/lesson_06_visualization.py
python lessons/lesson_08_ml.py
python lessons/lesson_09_capstone.py
python lessons/lesson_10_solutions.py
python lessons/lesson_12_weekly_report.py
python lessons/lesson_17_readme.py
echo "Done. See outputs/ and README.md"
