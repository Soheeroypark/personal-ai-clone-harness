#!/bin/bash
# 봇 실행 스크립트
# 사용법: 터미널에서 ./run.sh
cd "$(dirname "$0")"
source .venv/bin/activate
exec python bot.py
