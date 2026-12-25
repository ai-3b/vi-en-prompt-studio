#!/usr/bin/env bash
set -euo pipefail

echo "=== Dang dong goi VI-EN Prompt Studio ==="
python3 -m pip install --upgrade pip pyinstaller
pyinstaller --onefile --windowed --name "VI-EN-Prompt-Studio" src/vi_en_prompt_studio.py
echo ""
echo "Hoan tat! File thanh pham nam trong thu muc dist/"
