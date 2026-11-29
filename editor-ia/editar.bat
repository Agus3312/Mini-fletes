@echo off
REM Arrastra un video encima de este archivo para editarlo
cd /d "%~dp0"
python editar.py "%~1" --gpu
pause
