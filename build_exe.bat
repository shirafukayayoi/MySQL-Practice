@echo off
setlocal

python -m PyInstaller ^
  --onefile ^
  --name mysql-practice ^
  --collect-data mysql_practice ^
  run_cli.py

if errorlevel 1 (
  echo EXE build failed.
  exit /b 1
)

echo Build complete: dist\mysql-practice.exe
