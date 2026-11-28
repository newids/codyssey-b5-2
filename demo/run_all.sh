#!/usr/bin/env bash
# 모든 시연 시나리오를 차례로 실행한다. 사용법: bash demo/run_all.sh
set -euo pipefail
cd "$(dirname "$0")/.."
for scenario in demo/0*.txt; do
  echo "================ ${scenario} ================"
  python3 main.py < "${scenario}"
done
