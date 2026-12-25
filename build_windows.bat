@echo off
setlocal
cd /d "%~dp0"
python -c "import sys; assert sys.version_info >= (3,12), 'Python 3.12+ is required'; assert sys.platform == 'win32', 'Use native Windows CPython, not MSYS2 Python'"
if errorlevel 1 exit /b 1
python -m pip install -r requirements-build.txt
if errorlevel 1 exit /b 1
python -m PyInstaller --noconfirm --clean --onefile --windowed --name Dishcovery --add-data "PartA_ingredient.json;." --add-data "imgstore;imgstore" a_mainRun.py
if errorlevel 1 exit /b 1
echo Built dist\Dishcovery.exe

