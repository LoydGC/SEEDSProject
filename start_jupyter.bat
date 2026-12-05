@echo off
cd /d "%~dp0"
if exist ".env" (
  for /f "usebackq eol=# tokens=1,* delims==" %%a in (".env") do set "%%a=%%b"
)
if "%REOPT_API_KEY%"=="" echo WARNING: REOPT_API_KEY not set. Put REOPT_API_KEY=yourkey in .env here.
"C:\Users\loydg\.venvs\seeds\Scripts\python.exe" -m jupyter lab "reopt\api_notebook\reopt_api_runner.ipynb"
