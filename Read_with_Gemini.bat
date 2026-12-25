@echo off
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
echo.
echo  Reads the 200 fictional tickets with Gemini and measures the result.
echo  Your key is not saved anywhere. Get one at https://aistudio.google.com/apikey
echo.
python -m written_vs_done read --window && python -m written_vs_done site
echo.
pause
