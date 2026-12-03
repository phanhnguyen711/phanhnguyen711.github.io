@echo off
cd /d "%~dp0"
echo Gaussian Lab: http://localhost:8000
echo Keep this window open during the lab.
where py >nul 2>nul
if %errorlevel%==0 (
  py -m http.server 8000
) else (
  python -m http.server 8000
)
pause
