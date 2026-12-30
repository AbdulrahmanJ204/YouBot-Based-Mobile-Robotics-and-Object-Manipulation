@echo off
rem Opens Webots with ROS 2. Without ROS 2 you can open the world directly in Webots.
set "WORLD=%~dp0worlds\sorting_arena.wbt"
cd /d C:\dev\ros2-windows
"%USERPROFILE%\.pixi\bin\pixi.exe" run "C:\Program Files\Webots\msys64\mingw64\bin\webots.exe" --batch --mode=realtime "%WORLD%"
if errorlevel 1 pause
