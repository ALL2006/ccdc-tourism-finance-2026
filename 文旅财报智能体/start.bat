@echo off
REM ============================================
REM 文旅企业运营数据智能体 - 启动脚本
REM ============================================

echo.
echo ========================================
echo   文旅企业运营数据智能体
echo   正在启动服务...
echo ========================================
echo.

REM 获取脚本所在目录
set PROJECT_DIR=%~dp0
cd /d "%PROJECT_DIR%"

REM 检查虚拟环境
if not exist "venv\Scripts\python.exe" (
    echo [错误] 虚拟环境不存在！
    echo 请先运行: python -m venv venv
    echo 然后安装依赖: venv\Scripts\pip install -r backend\requirements.txt
    pause
    exit /b 1
)

REM 启动后端服务
echo [1/2] 正在启动后端API服务 (端口 8000)...
start "Backend API" cmd /k "cd /d \"%PROJECT_DIR%\" && venv\Scripts\python -m uvicorn backend.api.main:app --reload --host 0.0.0.0 --port 8000"

REM 等待后端启动
echo 等待后端服务启动...
timeout /t 5 /nobreak > nul

REM 检查前端依赖
if not exist "frontend\node_modules\" (
    echo [警告] 前端依赖未安装，正在安装...
    cd frontend
    call npm install
    cd ..
)

REM 启动前端服务
echo [2/2] 正在启动前端服务 (端口 5173)...
cd frontend
start "Frontend" cmd /k "npm run dev"
cd ..

echo.
echo ========================================
echo   系统启动完成！
echo ========================================
echo.
echo 后端API文档: http://localhost:8000/docs
echo 后端健康检查: http://localhost:8000/health
echo 前端应用: http://localhost:5173
echo.
echo 按任意键关闭此窗口...
pause > nul
