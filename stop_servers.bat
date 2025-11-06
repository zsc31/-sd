@echo off
chcp 65001 >nul
title 停止服务器

echo.
echo ========================================
echo  正在停止所有服务器...
echo ========================================
echo.

taskkill /f /im python.exe >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ 已停止Django服务器
) else (
    echo ℹ️  未找到运行的Django服务器
)

taskkill /f /im node.exe >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ 已停止前端服务器
) else (
    echo ℹ️  未找到运行的前端服务器
)

echo.
echo ✅ 所有服务器已停止！
echo.
echo 按任意键退出...
pause >nul
