@echo off
echo TradeLab-AI Backend sunucusu baslatiliyor...
cd /d %~dp0
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
pause

