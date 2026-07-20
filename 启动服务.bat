@echo off
chcp 65001 >nul
title 一次性链接生成器
echo ============================================
echo   一次性访问链接生成器 - 启动中...
echo ============================================
echo.

echo [1/2] 启动后端服务...
start "OneTimeLink-Backend" /min cmd /c "cd /d "%~dp0" && "C:\Users\25915\.workbuddy\binaries\python\versions\3.13.12\python.exe" server.py"
timeout /t 2 /nobreak >nul

echo [2/2] 启动内网穿透隧道...
start "OneTimeLink-Tunnel" /min cmd /c "cd /d "%~dp0tools" && cloudflared.exe tunnel --url http://localhost:9000"
timeout /t 8 /nobreak >nul

echo.
echo ============================================
echo   服务已启动！
echo.
echo   生成器页面: http://127.0.0.1:9000
echo   公网链接:    请查看 tunnel 窗口输出的 trycloudflare.com 地址
echo.
echo   注意: 公网链接每次重启都会变化
echo   关闭窗口或关机后链接失效
echo ============================================
echo.
echo 正在打开浏览器...
start "" "http://127.0.0.1:9000"
pause
