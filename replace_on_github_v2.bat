@echo off
setlocal
set "FOLDER=C:\Users\HASNA\Documents\two_apps_project\two_apps_project"
set "REPO=https://github.com/Hasnainsaleemkhan/sociolinguistics-final-project.git"

where git >nul 2>nul
if errorlevel 1 goto nogit
cd /d "%FOLDER%"
if errorlevel 1 goto nofolder
if not exist "run_all.py" goto wrongfolder
if not exist "data\pak_identity\validation_sample.csv" goto wrongfolder
if not exist "graphs\both_apps_complaints.png" goto wrongfolder

rem Files that must not become public: paper drafts and CSVs with reviewer names
>.gitignore echo *.docx
>>.gitignore echo *_reviews.csv
>>.gitignore echo *.zip
>>.gitignore echo blind_*
>>.gitignore echo __pycache__/

if not exist ".git" git init
if errorlevel 1 goto failed
git config user.name "Hasnainsaleemkhan"
git config user.email "Hasnainsaleemkhan@users.noreply.github.com"
git config core.autocrlf false
git symbolic-ref HEAD refs/heads/main
git remote remove origin >nul 2>nul
git remote add origin "%REPO%"

echo Connecting to GitHub. Sign in if a window opens.
git fetch origin
if errorlevel 1 goto failed
rem Continue from the current repository, so its history is kept
git rev-parse --verify -q origin/main >nul 2>nul
if errorlevel 1 goto add
git reset -q origin/main
if errorlevel 1 goto failed

:add
git add -A
if errorlevel 1 goto failed
git diff --cached --quiet
if not errorlevel 1 goto push
echo.
echo These files will change on GitHub. A = added, M = updated, D = deleted, R = renamed
git diff --cached --name-status
echo.
choice /c YN /m "Continue"
if errorlevel 2 goto cancelled
git commit -q -m "Update data, code, graphs and results"
if errorlevel 1 goto failed

:push
git push -u origin main
if errorlevel 1 goto failed
echo.
echo DONE. Open this page to check it:
echo https://github.com/Hasnainsaleemkhan/sociolinguistics-final-project
goto end

:cancelled
echo Cancelled. Nothing was changed on GitHub.
goto end
:nogit
echo Git is not installed. Get it from https://git-scm.com/download/win and run this file again.
goto end
:nofolder
echo Folder not found: %FOLDER%
goto end
:wrongfolder
echo This is not the project folder, or files are missing, so nothing was uploaded: %FOLDER%
goto end
:failed
echo.
echo FAILED. Nothing more was done. Send a screenshot of the message above.
:end
pause
