"""
FastAPI主应用

文旅企业运营数据智能体 - 后端API服务
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from pydantic import ValidationError
import sys
from pathlib import Path

# 添加backend到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.analysis.service import AnalysisService
from core.agent.llm_agent import LLMTourismAgent
from api.exceptions import (
    AppException,
    app_exception_handler,
    validation_exception_handler,
    general_exception_handler
)

# 导入端点路由
from api.endpoints import analysis, chat, report
from api.endpoints import esg
from api.endpoints import comparison
from api.endpoints import data
from api.endpoints import news
from api.endpoints import auth  # 新增认证路由


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时初始化
    print("Starting Tourism Financial Report AI Agent API...")
    app.state.analysis_service = AnalysisService()
    app.state.llm_agent = LLMTourismAgent()
    print("Services initialized successfully")
    yield
    # 关闭时清理资源
    print("Shutting down API...")


# 创建FastAPI应用
app = FastAPI(
    title="文旅企业运营数据智能体 API",
    description="基于AI Agent的文旅上市公司财务分析与风险评估系统",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境需限制
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册异常处理器
app.add_exception_handler(AppException, app_exception_handler)
app.add_exception_handler(ValidationError, validation_exception_handler)
app.add_exception_handler(Exception, general_exception_handler)

# 注册路由，添加/api前缀
app.include_router(auth.router, prefix="/api")  # 认证路由
app.include_router(analysis.router, prefix="/api")
app.include_router(chat.router, prefix="/api")
app.include_router(report.router, prefix="/api")
app.include_router(esg.router, prefix="/api")
app.include_router(comparison.router, prefix="/api")
app.include_router(data.router, prefix="/api")
app.include_router(news.router, prefix="/api")


# 根路径
@app.get("/", tags=["Root"])
async def root():
    """根路径"""
    return {
        "message": "文旅企业运营数据智能体 API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc",
        "health": "/health"
    }


# 健康检查
@app.get("/health", tags=["Health"])
async def health():
    """健康检查"""
    return {
        "status": "healthy",
        "services": {
            "analysis_service": "running",
            "llm_agent": "running"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
