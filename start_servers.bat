@echo off
chcp 65001 >nul
cd /d "%~dp0"
title 实验室设备管理系统 - 服务器启动器

echo.
echo ========================================
echo  实验室设备管理系统 - 服务器启动器
echo ========================================
echo.
echo  正在启动服务器...
echo  - Django服务器: http://localhost:8000
echo  - 前端服务器:   http://localhost:8084
echo.

echo [1/2] 启动Django服务器 (端口: 8000)...
start "Django服务器" /min cmd /c "python manage.py runserver 0.0.0.0:8000"
echo      Django服务器已启动 (最小化窗口)
echo.

timeout /t 3 >nul

echo [2/2] 启动前端服务器 (端口: 8084)...
cd frontend
start "前端服务器" /min cmd /c "npm run serve"
cd ..
echo      前端服务器已启动 (最小化窗口)
echo.

echo ========================================
echo  ✅ 服务器启动完成！
echo.
echo  📱 移动端验证页面: http://localhost:8000/mobile-verify
echo  🖥️  管理后台:       http://localhost:8084
echo  🌐 外部访问:        http://1116zzfn62934.vicp.fun:19876
echo.
echo  📋 端口映射:
echo      - Django: 8000
echo      - 前端:   8084
echo.
echo  ⚠️  请确保您的内网穿透已映射到 8084 端口！
echo ========================================
echo.
echo  按任意键退出...
pause >nul
