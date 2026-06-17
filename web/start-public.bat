@echo off
cd /d "%~dp0"
if not exist ".next" (
  echo [Content Agent] Build lan dau...
  call npm run build
)
echo [Content Agent] Mo web (8502) + Cloudflare tunnel...
start "Content Agent Web" cmd /k "npm run start"
timeout /t 4 >nul
rem Doi "content-agent" thanh ten tunnel cua ban (xem README muc Deploy Cloudflare tunnel).
start "Cloudflare Tunnel" cmd /k "cloudflared tunnel run content-agent"
echo Dong 2 cua so cmd de tat.
