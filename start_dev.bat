@echo off
rem ================================================
rem  ComfyMediaViewer dev launcher (run from source, no PyInstaller)
rem  Python lookup order (override with CMV_PYTHON):
rem    %CMV_PYTHON% -> .venv / venv inside this folder -> python on PATH
rem  Extra args are passed through, e.g.:
rem    start_dev.bat --root "D:////Images"
rem    start_dev.bat --lan
rem  NOTE 1: keep this file ASCII-only - cmd.exe parses .bat in the ANSI codepage.
rem  NOTE 2: use goto instead of if(...) blocks around %PILTARGET% / %PY% -
rem          the project folder name may contain parentheses, and a bare ")"
rem          from %-expansion inside a parenthesized block aborts the script.
rem ================================================
setlocal
set "CMV_LAST_PATH="
set "PY="
if not defined CMV_PYTHON goto py_detect
set "PY=%CMV_PYTHON:"=%"
:py_detect
if not defined PY if exist "%~dp0.venv\Scripts\python.exe" set "PY=%~dp0.venv\Scripts\python.exe"
if not defined PY if exist "%~dp0venv\Scripts\python.exe" set "PY=%~dp0venv\Scripts\python.exe"
if not defined PY set "PY=python"

rem Pillow check: install into a project-local isolated dir if missing.
rem V2.12.1: default pypi times out on many CN networks - retry via TUNA mirror,
rem then verify the import and print a clear warning if it still failed.
set "PILTARGET=%~dp0.pil-fallback"
if not exist "%PILTARGET%" goto pil_probe
call :append_path "%PILTARGET%"
:pil_probe
"%PY%" -c "import PIL" 2>nul
if not errorlevel 1 goto pil_ok
echo [start_dev] Pillow not found, installing into %PILTARGET% ...
"%PY%" -m pip install -q --only-binary :all: --timeout 15 --retries 1 --target "%PILTARGET%" pillow
if not errorlevel 1 goto pil_have
echo [start_dev] default index failed, retrying via TUNA mirror ...
"%PY%" -m pip install -q --only-binary :all: --timeout 15 --retries 1 --target "%PILTARGET%" -i https://pypi.tuna.tsinghua.edu.cn/simple pillow
if errorlevel 1 goto pil_check
:pil_have
call :append_path "%PILTARGET%"
:pil_check
"%PY%" -c "import PIL" 2>nul
if errorlevel 1 echo [start_dev] WARNING: Pillow install failed, thumbnails/dedup stay disabled.
:pil_ok

rem NSFW engine check (onnxruntime + numpy): optional, same isolated-dir trick as Pillow.
rem Missing it only disables content detection - everything else keeps working.
rem Use --only-binary :all: with short timeout so unsupported Python versions (e.g. 3.14)
rem or slow networks fail fast instead of hanging before server startup.
set "NSFWTARGET=%~dp0.nsfw-fallback"
if not exist "%NSFWTARGET%" goto nsfw_probe
call :append_path "%NSFWTARGET%"
:nsfw_probe
"%PY%" -c "import onnxruntime, numpy" 2>nul
if not errorlevel 1 goto nsfw_ok
if "%CMV_SKIP_NSFW_INSTALL%"=="1" goto nsfw_ok
echo [start_dev] NSFW engine not found, trying binary wheel install into %NSFWTARGET% ...
"%PY%" -m pip install -q --only-binary :all: --timeout 15 --retries 1 --target "%NSFWTARGET%" onnxruntime numpy
if not errorlevel 1 goto nsfw_set
echo [start_dev] default index failed, retrying via TUNA mirror ...
"%PY%" -m pip install -q --only-binary :all: --timeout 15 --retries 1 --target "%NSFWTARGET%" -i https://pypi.tuna.tsinghua.edu.cn/simple onnxruntime numpy
if errorlevel 1 goto nsfw_check
:nsfw_set
call :append_path "%NSFWTARGET%"
:nsfw_check
"%PY%" -c "import onnxruntime, numpy" 2>nul
if errorlevel 1 echo [start_dev] WARNING: NSFW engine unavailable on this Python, content detection stays disabled.
:nsfw_ok

title ComfyMediaViewer dev (source)
echo [start_dev] python = %PY%
echo [start_dev] starting http://127.0.0.1:8765/ ...
"%PY%" "%~dp0server.py" %*
echo.
echo [start_dev] server exited.
pause
exit /b

:append_path
if /i "%~1"=="%CMV_LAST_PATH%" exit /b
if defined PYTHONPATH goto append_existing
set "PYTHONPATH=%~1"
goto path_added
:append_existing
set "PYTHONPATH=%PYTHONPATH%;%~1"
:path_added
set "CMV_LAST_PATH=%~1"
exit /b
