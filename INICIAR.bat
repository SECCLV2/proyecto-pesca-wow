@echo off
rem ============================================================
rem  PROYECTO PESCA WOW  -  Desarrollado por CUERVO 49 ;)
rem  Doble clic aqui. Deja el PC listo solo y ejecuta.
rem ============================================================
title PROYECTO PESCA WOW - CUERVO 49
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup.ps1"
echo.
echo El programa se cerro. Pulsa una tecla para salir.
pause >nul
