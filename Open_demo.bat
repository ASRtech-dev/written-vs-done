@echo off
cd /d "%~dp0"
echo.
echo  The demo is open at http://127.0.0.1:8088
echo  Close this window to stop it.
echo.
start "" http://127.0.0.1:8088
python -m http.server 8088 --bind 127.0.0.1 -d docs
