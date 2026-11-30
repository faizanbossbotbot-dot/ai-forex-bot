@echo off
cd /d %~dp0
if not exist venv\Scripts\python.exe (
  echo Creating Python environment...
  py -3.12 -m venv venv
  if errorlevel 1 py -3 -m venv venv
)
venv\Scripts\python.exe -m pip install --upgrade pip
venv\Scripts\python.exe -m pip install -r requirements.txt
 echo.
echo Open MT5 and sign in. Then launching local dashboard...
venv\Scripts\python.exe app.py
pause
