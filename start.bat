@echo off
setlocal EnableExtensions
cd /d "%~dp0"
chcp 65001 >nul
title Σταυρόλεξο

echo.
echo  Σταυρόλεξο — εκκίνηση
echo  Φάκελος: %CD%
echo.

REM --- Find Python ---
set "PYEXE="
where py >nul 2>&1 && (
  py -3 -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 11) else 1)" >nul 2>&1 && set "PYEXE=py -3"
)
if not defined PYEXE (
  where python >nul 2>&1 && (
    python -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 11) else 1)" >nul 2>&1 && set "PYEXE=python"
  )
)

if not defined PYEXE (
  echo  Δεν βρέθηκε Python 3.11+. Γίνεται προσπάθεια εγκατάστασης...
  where winget >nul 2>&1 && (
    winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements
  )
  where py >nul 2>&1 && set "PYEXE=py -3"
  if not defined PYEXE where python >nul 2>&1 && set "PYEXE=python"
)

if not defined PYEXE (
  echo.
  echo  ΣΦΑΛΜΑ: Δεν βρέθηκε Python.
  echo  Εγκαταστήστε το Python 3.11 ή νεότερο από https://www.python.org/downloads/
  echo  και τρέξτε ξανά αυτό το αρχείο.
  echo.
  pause
  exit /b 1
)

REM --- Virtual environment ---
if not exist ".venv\Scripts\python.exe" (
  echo  Δημιουργία περιβάλλοντος Python...
  %PYEXE% -m venv .venv
  if errorlevel 1 (
    echo  ΣΦΑΛΜΑ: Δεν δημιουργήθηκε το περιβάλλον Python.
    pause
    exit /b 1
  )
)

call ".venv\Scripts\activate.bat"
python -m pip install --upgrade pip >nul
python -m pip install -r requirements.txt
if errorlevel 1 (
  echo  ΣΦΑΛΜΑ: Δεν εγκαταστάθηκαν τα απαραίτητα πακέτα.
  pause
  exit /b 1
)

REM --- Word database ---
python -c "from pathlib import Path; from crossword.db_ready import ensure_word_database; ensure_word_database(Path('data'))"
if errorlevel 1 (
  echo  ΣΦΑΛΜΑ: Δεν δημιουργήθηκε η βάση λέξεων.
  pause
  exit /b 1
)

REM --- If server already running, just open the browser ---
powershell -NoProfile -Command "try { (Invoke-WebRequest -UseBasicParsing http://127.0.0.1:5000/health -TimeoutSec 2).StatusCode } catch { exit 1 }" >nul 2>&1
if %errorlevel%==0 (
  start "" "http://127.0.0.1:5000/"
  exit /b 0
)

echo  Εκκίνηση εφαρμογής...
start "Σταυρόλεξο server" /min cmd /c "cd /d "%~dp0" && call .venv\Scripts\activate.bat && python app.py"

set /a tries=0
:wait
set /a tries+=1
powershell -NoProfile -Command "try { (Invoke-WebRequest -UseBasicParsing http://127.0.0.1:5000/health -TimeoutSec 2).StatusCode } catch { exit 1 }" >nul 2>&1
if %errorlevel%==0 goto ready
if %tries% GEQ 30 (
  echo.
  echo  ΣΦΑΛΜΑ: Η εφαρμογή δεν ξεκίνησε.
  echo  Ανοίξτε το αρχείο start.bat ξανά ή ελέγξτε αν η θύρα 5000 είναι ελεύθερη.
  pause
  exit /b 1
)
timeout /t 1 /nobreak >nul
goto wait

:ready
echo  Έτοιμο. Ανοίγει ο browser...
start "" "http://127.0.0.1:5000/"
exit /b 0
