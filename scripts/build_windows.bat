@echo off
chcp 65001 >nul
echo === Dang dong goi VI-EN Prompt Studio cho Windows ===
python -m pip install --upgrade pip pyinstaller
pyinstaller --onefile --noconsole --name "VI-EN-Prompt-Studio" src/vi_en_prompt_studio.py
echo.
echo Hoan tat! File .exe nam tai: dist\VI-EN-Prompt-Studio.exe
pause
