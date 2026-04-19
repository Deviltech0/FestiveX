@echo off
REM =====================================================================
REM FestiveX - one-click Cloud Run deployment.
REM Thin wrapper that sets env vars and invokes infra\deploy.ps1.
REM
REM Usage (from repo root):
REM     deploy.bat
REM Optional overrides:
REM     deploy.bat my-project-id         REM override PROJECT
REM     deploy.bat my-project-id us-central1
REM =====================================================================
setlocal
set "ROOT=%~dp0"

REM --- gcloud on PATH? --------------------------------------------------
where gcloud >nul 2>&1
if errorlevel 1 (
    echo [festivex-deploy] ERROR: gcloud CLI not found on PATH.
    echo Install from https://cloud.google.com/sdk/docs/install, then run 'gcloud init'.
    exit /b 1
)

REM --- PROJECT: arg > env > gcloud default ------------------------------
if not "%~1"=="" (
    set "PROJECT=%~1"
) else if not defined PROJECT (
    for /f "usebackq tokens=*" %%P in (`gcloud config get-value project 2^>nul`) do set "PROJECT=%%P"
)
if not defined PROJECT (
    echo [festivex-deploy] ERROR: no GCP project set.
    echo Run 'gcloud config set project YOUR-PROJECT-ID' or pass it as arg 1.
    exit /b 1
)

REM --- REGION: arg 2 > env > default ------------------------------------
if not "%~2"=="" (
    set "REGION=%~2"
) else if not defined REGION (
    set "REGION=asia-south1"
)

REM --- GOOGLE_API_KEY: env > .env file ---------------------------------
if not defined GOOGLE_API_KEY (
    if exist "%ROOT%.env" (
        for /f "usebackq tokens=1,* delims==" %%A in ("%ROOT%.env") do (
            if /i "%%A"=="GOOGLE_API_KEY" set "GOOGLE_API_KEY=%%B"
        )
    )
)

echo.
echo [festivex-deploy] PROJECT  = %PROJECT%
echo [festivex-deploy] REGION   = %REGION%
if defined GOOGLE_API_KEY (
    echo [festivex-deploy] Gemini   = enabled
) else (
    echo [festivex-deploy] Gemini   = fallback (no key, agents will use deterministic mode)
)
echo.

REM --- PowerShell availability check -----------------------------------
where powershell >nul 2>&1
if errorlevel 1 (
    echo [festivex-deploy] ERROR: powershell.exe not found.
    exit /b 1
)

REM --- Launch the real deploy script -----------------------------------
powershell.exe -NoProfile -ExecutionPolicy Bypass ^
    -Command "[Console]::OutputEncoding=[System.Text.Encoding]::UTF8; & '%ROOT%infra\deploy.ps1'"
set "RC=%ERRORLEVEL%"

echo.
if "%RC%"=="0" (
    echo [festivex-deploy] Deployment finished successfully.
) else (
    echo [festivex-deploy] Deployment failed with exit code %RC%.
)
endlocal & exit /b %RC%
