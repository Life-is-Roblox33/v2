@echo off
rem Starts Rojo minimized when Windows logs in. Copy this file into your Startup folder (Win+R, type shell:startup).
rem Portable: uses the V2_REPO user environment variable that setup\onboard.ps1 sets to your clones folder.
rem Uses your own tools\Start Rojo.bat if you have one (git-ignored), else setup\start-rojo.ps1 (game: %V2_ROJO_GAME% or grow-a-monster).
if not defined V2_REPO (
  echo V2_REPO is not set. Run setup\onboard.ps1 once, then sign out and back in.
  pause
  exit /b 1
)
if exist "%V2_REPO%\tools\Start Rojo.bat" (
  start "Rojo" /min "%V2_REPO%\tools\Start Rojo.bat"
) else (
  start "Rojo" /min powershell -NoProfile -ExecutionPolicy Bypass -File "%V2_REPO%\setup\start-rojo.ps1"
)
