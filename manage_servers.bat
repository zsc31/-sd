@echo off
chcp 65001
title 服务器管理工具

:menu
cls
echo.
echo ========================================
echo  实验室设备管理系统 - 服务器管理
echo ========================================
echo.
echo  当前运行的服务：
echo.
tasklist /FI "IMAGENAME eq python.exe" 2>NUL | find /I "python.exe">NUL
if "%ERRORLEVEL%"=="0" (
    echo  [运行中] Django服务器 (python.exe)
) else (
    echo  [未运行] Django服务器
)

tasklist /FI "IMAGENAME eq node.exe" 2>NUL | find /I "node.exe">NUL
if "%ERRORLEVEL%"=="0" (
    echo  [运行中] 前端服务器 (node.exe)
) else (
    echo  [未运行] 前端服务器
)

echo.
echo ========================================
echo.
echo  1. 启动所有服务
echo  2. 停止所有服务
echo  3. 重启Django服务器
echo  4. 重启前端服务器
echo  5. 查看服务日志
echo  0. 退出
echo.
echo ========================================
echo.

set /p choice=请选择操作 [0-5]:

if "%choice%"=="1" goto start_all
if "%choice%"=="2" goto stop_all
if "%choice%"=="3" goto restart_django
if "%choice%"=="4" goto restart_frontend
if "%choice%"=="5" goto view_logs
if "%choice%"=="0" goto exit
goto menu

:start_all
echo.
echo 正在启动所有服务...
echo.

:: 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python，请先安装Python
    pause
    goto menu
)

:: 检查npm
npm --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到npm，请先安装Node.js
    pause
    goto menu
)

:: 设置环境变量
set DJANGO_SETTINGS_MODULE=lab_system.settings
set PYTHONIOENCODING=utf-8

:: 启动Django
echo [1/2] 启动Django服务器...
start "Django服务器" /min cmd /c "python manage.py runserver 0.0.0.0:8000"
timeout /t 3 /nobreak >nul

:: 启动前端
echo [2/2] 启动前端服务器...
cd frontend
start "前端服务器" cmd /c "npm run serve"
cd ..

timeout /t 8 /nobreak >nul
echo.
echo 所有服务启动完成！
echo.
echo  Django API:    http://localhost:8000
echo  前端管理:      http://localhost:8081
echo  移动验证:      http://localhost:8081/mobile-verify
echo.
pause
goto menu

:stop_all
echo.
echo 正在停止所有服务...
echo.

:: 停止Django服务器
taskkill /FI "WINDOWTITLE eq Django服务器*" /T /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq python.exe*" /T /F >nul 2>&1

:: 停止前端服务器
taskkill /FI "WINDOWTITLE eq 前端服务器*" /T /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq node.exe*" /T /F >nul 2>&1

timeout /t 2 /nobreak >nul
echo 所有服务已停止。
pause
goto menu

:restart_django
echo.
echo 重启Django服务器...
echo.

taskkill /FI "WINDOWTITLE eq Django服务器*" /T /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq python.exe*" /T /F >nul 2>&1
timeout /t 2 /nobreak >nul

start "Django服务器" /min cmd /c "python manage.py runserver 0.0.0.0:8000"
timeout /t 5 /nobreak >nul

echo Django服务器已重启。
pause
goto menu

:restart_frontend
echo.
echo 重启前端服务器...
echo.

taskkill /FI "WINDOWTITLE eq 前端服务器*" /T /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq node.exe*" /T /F >nul 2>&1
timeout /t 2 /nobreak >nul

cd frontend
start "前端服务器" cmd /c "npm run serve"
cd ..

timeout /t 10 /nobreak >nul

echo 前端服务器已重启。
pause
goto menu

:view_logs
echo.
echo ========================================
echo  服务状态检查
echo ========================================
echo.

echo Django服务进程：
tasklist /FI "IMAGENAME eq python.exe" 2>NUL | find /I "python"
echo.

echo 前端服务进程：
tasklist /FI "IMAGENAME eq node.exe" 2>NUL | find /I "node"
echo.

echo 端口占用情况：
netstat -ano | findstr ":8000" 2>NUL
netstat -ano | findstr ":8081" 2>NUL

echo.
pause
goto menu

:exit
exit /b 0
