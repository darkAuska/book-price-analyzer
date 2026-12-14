@echo off
setlocal
pushd "%~dp0" || exit /b 1
set "TCL_LIBRARY=%CD%\runtime\tcl\tcl8.6"
set "TK_LIBRARY=%CD%\runtime\tcl\tk8.6"
"runtime\python.exe" -B "app.py"
if errorlevel 1 (
 echo Could not start BookPrice. Extract the entire ZIP before running Start.bat.
 pause
)
popd
endlocal
