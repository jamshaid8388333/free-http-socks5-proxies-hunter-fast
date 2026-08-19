@echo off
setlocal
python -m pip install --upgrade pyinstaller PySocks
pyinstaller --noconfirm --clean --onefile --windowed --name FreeFastestWorkingProxiesHunter blackcat_proxy_app.py
echo.
echo Build complete: dist\FreeFastestWorkingProxiesHunter.exe
pause
