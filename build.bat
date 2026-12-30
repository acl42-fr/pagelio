@echo off
rem Construit dist\Pagelio\ (exe), dist\Pagelio-Setup-X.exe (installeur) et dist\Pagelio-X.zip
cd /d "%~dp0"
".venv\Scripts\python.exe" -m PyInstaller --noconfirm --clean --windowed --name "Pagelio" ^
  --icon assets\pdfstudio.ico --add-data "tessdata;tessdata" ^
  --add-data "LICENSE;." --add-data "COMPOSANTS.md;." --add-data "licences;licences" --add-data "langues;langues" ^
  --collect-data pdf2docx ^
  --exclude-module PySide6.QtWebEngineCore --exclude-module PySide6.QtWebEngineWidgets ^
  --exclude-module PySide6.QtWebEngineQuick --exclude-module PySide6.Qt3DCore ^
  --exclude-module PySide6.QtQuick --exclude-module PySide6.QtQml --exclude-module PySide6.QtMultimedia ^
  --exclude-module PySide6.QtCharts --exclude-module PySide6.QtDataVisualization --exclude-module PySide6.QtPdf ^
  --exclude-module tkinter --exclude-module matplotlib --exclude-module onnxruntime --exclude-module pymupdf_layout ^
  run.py || exit /b 1
rem rendu OpenGL logiciel inutile (20 Mo)
del /q "dist\Pagelio\_internal\PySide6\opengl32sw.dll" 2>nul
".venv\Scripts\python.exe" -c "from app.core import APP_VERSION; print(APP_VERSION)" > build\ver.txt
set /p VER=<build\ver.txt
if "%VER%"=="" exit /b 1
del /q dist\Pagelio-*.zip dist\Pagelio-Setup-*.exe 2>nul
"%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe" /Q /DAppVersion=%VER% installer.iss || exit /b 1
powershell -NoProfile -Command "Compress-Archive -Path 'dist\Pagelio' -DestinationPath 'dist\Pagelio-%VER%.zip' -CompressionLevel Optimal" || exit /b 1
echo Version %VER% construite.
