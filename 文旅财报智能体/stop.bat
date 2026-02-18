@echo off
REM ============================================
REM 文旅企业运营数据智能体 - 停止服务脚本
REM ============================================

echo.
echo ========================================
echo   正在停止服务...
echo ========================================
echo.

REM 停止后端和前端服务
echo [1/2] 正在停止后端API服务...
taskkill /FI "WINDOWTITLE eq Backend API*" /T /F 2>nul

echo [2/2] 正在停止前端服务...
taskkill /FI "WINDOWTITLE eq Frontend*" /T /F 2>nul

REM 如果上面的命令没成功，尝试按端口杀死进程
echo 检查并清理端口占用...
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":8000"') do (
    taskkill /F /PID %%a 2>nul
)
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":5173"') do (
    taskkill /F /PID %%a 2>nul
)

echo.
echo ========================================
echo   服务已停止
echo ========================================
echo.
pause
