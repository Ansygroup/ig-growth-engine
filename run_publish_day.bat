@echo off
REM Backup daily publisher — runs even when Hermes Desktop is off.
REM Fire-and-forget: log to ~/.hermes/logs/ig-publish.log
REM Load Composio key from ig-growth-engine/.env (NEVER hardcode — leaked key rotated)
for /f "usebackq tokens=1,* delims==" %%A in ("C:\Users\ansy0\ig-growth-engine\.env") do (
  if "%%A"=="COMPOSIO_API_KEY" set "COMPOSIO_API_KEY=%%B"
  if "%%A"=="COMPOSIO_IG_CA_ID" set "COMPOSIO_IG_CA_ID=%%B"
)
if not defined COMPOSIO_API_KEY (
  echo COMPOSIO_API_KEY missing — fill ig-growth-engine/.env after rotating the leaked key >> "%LOG%"
  exit /b 3
)
set PYTHON=C:\Users\ansy0\AppData\Local\hermes\hermes-agent\venv\Scripts\python.exe
set ENGINE=C:\Users\ansy0\ig-growth-engine\publish_day.py
set LOG=C:\Users\ansy0\.hermes\logs\ig-publish.log
echo === %DATE% %TIME% === >> "%LOG%"
cd /d C:\Users\ansy0\ig-growth-engine
"%PYTHON%" "%ENGINE%" >> "%LOG%" 2>&1
echo --- end (exit %ERRORLEVEL%) --- >> "%LOG%"
