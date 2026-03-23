"""
认证API端点 - 登录/登出/用户验证
"""
from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Optional
import secrets
import time

router = APIRouter(prefix="/auth", tags=["认证"])

# 简单的Token存储（生产环境应使用Redis或数据库）
active_tokens = {}

# 角色配置
ROLE_CONFIG = {
    "investor": {
        "name": "投资者",
        "route": "/investor/overview",
        "icon": "TrendCharts",
        "description": "投资决策支持，公司分析对比"
    },
    "enterprise": {
        "name": "企业管理者",
        "route": "/enterprise/overview",
        "icon": "OfficeBuilding",
        "description": "企业诊断优化，健康度评估"
    },
    "regulator": {
        "name": "监管机构",
        "route": "/regulator/overview",
        "icon": "Management",
        "description": "行业监控预警，合规分析"
    },
    "developer": {
        "name": "开发者",
        "route": "/data/overview",
        "icon": "DataAnalysis",
        "description": "全部权限，数据管理"
    }
}

# 用户数据库（生产环境应使用真实数据库）
USERS = {
    "investor": {
        "id": "1",
        "username": "investor",
        "password": "investor123",
        "role": "investor",
        "role_name": "投资者"
    },
    "enterprise": {
        "id": "2",
        "username": "enterprise",
        "password": "enterprise123",
        "role": "enterprise",
        "role_name": "企业管理者"
    },
    "regulator": {
        "id": "3",
        "username": "regulator",
        "password": "regulator123",
        "role": "regulator",
        "role_name": "监管机构"
    },
    "developer": {
        "id": "4",
        "username": "developer",
        "password": "developer123",
        "role": "developer",
        "role_name": "开发者"
    }
}


class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    success: bool
    user: Optional[dict] = None
    token: Optional[str] = None
    message: Optional[str] = None


@router.post("/login", response_model=LoginResponse)
async def login(request: LoginRequest):
    """
    用户登录
    """
    user = USERS.get(request.username)
    
    if not user or user["password"] != request.password:
        return LoginResponse(
            success=False,
            message="用户名或密码错误"
        )
    
    # 生成Token
    token = f"token_{secrets.token_hex(32)}"
    
    # 存储Token（24小时有效）
    active_tokens[token] = {
        "user_id": user["id"],
        "username": user["username"],
        "role": user["role"],
        "role_name": user["role_name"],
        "expires_at": time.time() + 24 * 60 * 60
    }
    
    return LoginResponse(
        success=True,
        user={
            "id": user["id"],
            "username": user["username"],
            "role": user["role"],
            "roleName": user["role_name"]
        },
        token=token
    )


@router.post("/logout")
async def logout(credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer())):
    """
    用户登出
    """
    token = credentials.credentials
    if token in active_tokens:
        del active_tokens[token]
    return {"success": True, "message": "已退出登录"}


@router.get("/verify")
async def verify_token(credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer())):
    """
    验证Token有效性
    """
    token = credentials.credentials
    
    if token not in active_tokens:
        raise HTTPException(status_code=401, detail="无效Token")
    
    token_info = active_tokens[token]
    
    # 检查是否过期
    if time.time() > token_info["expires_at"]:
        del active_tokens[token]
        raise HTTPException(status_code=401, detail="Token已过期")
    
    return {
        "success": True,
        "user": {
            "id": token_info["user_id"],
            "username": token_info["username"],
            "role": token_info["role"],
            "roleName": token_info["role_name"]
        }
    }


@router.get("/roles")
async def get_roles():
    """
    获取所有角色配置
    """
    return {
        "success": True,
        "roles": ROLE_CONFIG
    }


@router.post("/guest", response_model=LoginResponse)
async def guest_login():
    """
    游客登录 - 以投资者身份自动登录，用于快速演示
    """
    # 使用投资者账号作为游客登录
    user = USERS["investor"]

    # 生成Token
    token = f"token_{secrets.token_hex(32)}"

    # 存储Token（24小时有效）
    active_tokens[token] = {
        "user_id": user["id"],
        "username": user["username"],
        "role": user["role"],
        "role_name": user["role_name"],
        "expires_at": time.time() + 24 * 60 * 60
    }

    return LoginResponse(
        success=True,
        user={
            "id": user["id"],
            "username": user["username"],
            "role": user["role"],
            "roleName": user["role_name"]
        },
        token=token
    )


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer())):
    """
    依赖项：获取当前登录用户
    """
    token = credentials.credentials
    
    if token not in active_tokens:
        raise HTTPException(status_code=401, detail="未登录或Token已过期")
    
    token_info = active_tokens[token]
    
    # 检查是否过期
    if time.time() > token_info["expires_at"]:
        del active_tokens[token]
        raise HTTPException(status_code=401, detail="Token已过期，请重新登录")
    
    return {
        "id": token_info["user_id"],
        "username": token_info["username"],
        "role": token_info["role"],
        "role_name": token_info["role_name"]
    }
