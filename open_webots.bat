@echo off
set "WORLD=%~dp0worlds\sorting_arena.wbt"
set "ROS2_PATH=C:\dev\ros2-windows\bin"
cd /d C:\dev\ros2-windows
"%USERPROFILE%\.pixi\bin\pixi.exe" run "C:\Program Files\Webots\msys64\mingw64\bin\webots.exe" --batch --mode=realtime "%WORLD%"
if errorlevel 1 pause
