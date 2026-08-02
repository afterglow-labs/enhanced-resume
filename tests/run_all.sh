#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
for t in test_manifest.sh test_ervault_index.sh test_ervault_resume.sh test_hook.sh test_skills_frontmatter.sh test_er_alias.sh test_save_skill.sh test_continue_skill.sh; do
  printf '%-32s ' "$t"; bash "$t"
done
printf '%-32s ' "test_ervault_reliability.py"; python3 test_ervault_reliability.py
printf '%-32s ' "test_hook_windows.py"; python3 test_hook_windows.py
echo "ALL PASS"
