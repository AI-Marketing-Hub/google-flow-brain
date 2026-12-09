@echo off
setlocal EnableExtensions DisableDelayedExpansion

if defined PYTHON_BIN goto custom_python
py -3 -c "import sys; sys.exit(sys.version_info < (3, 11))" >nul 2>&1
if not errorlevel 1 goto launcher
python -c "import sys; sys.exit(sys.version_info < (3, 11))" >nul 2>&1
if not errorlevel 1 goto python

echo ERROR: Python 3.11 or newer is required. Install Python or set PYTHON_BIN to python.exe. 1>&2
exit /b 1

:custom_python
"%PYTHON_BIN%" -X utf8 "%~dp0scripts\install_runtime.py" %*
exit /b %errorlevel%

:launcher
py -3 -X utf8 "%~dp0scripts\install_runtime.py" %*
exit /b %errorlevel%

:python
python -X utf8 "%~dp0scripts\install_runtime.py" %*
exit /b %errorlevel%
