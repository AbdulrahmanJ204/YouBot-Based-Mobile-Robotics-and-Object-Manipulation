@echo off
set "WORLD=%~dp0worlds\sorting_arena.wbt"
set "ROS2_PATH=C:\dev\ros2-windows\bin"
set "WEBOTS=C:\Program Files\Webots\msys64\ucrt64\bin\webots.exe"
if not exist "%WEBOTS%" set "WEBOTS=C:\Program Files\Webots\msys64\mingw64\bin\webots.exe"
cd /d C:\dev\ros2-windows
"%USERPROFILE%\.pixi\bin\pixi.exe" run "%WEBOTS%" --batch --mode=realtime "%WORLD%"
if errorlevel 1 pause
