"""
API异常处理

定义自定义异常类和全局异常处理器。
"""

from fastapi import Request, status
from fastapi.responses import JSONResponse
from typing import Any, Dict
from datetime import datetime
from pydantic import ValidationError


# ==================== 自定义异常 ====================

class AppException(Exception):
    """
    基础应用异常

    所有业务异常都应继承此类。
    """

    def __init__(
        self,
        message: str,
        error_code: str = "APP_ERROR",
        status_code: int = status.HTTP_400_BAD_REQUEST
    ):
        self.message = message
        self.error_code = error_code
        self.status_code = status_code
        super().__init__(message)


class ValidationException(AppException):
    """验证错误（422）"""

    def __init__(self, message: str):
        super().__init__(
            message=message,
            error_code="VALIDATION_ERROR",
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY
        )


class NotFoundException(AppException):
    """资源未找到（404）"""

    def __init__(self, message: str):
        super().__init__(
            message=message,
            error_code="NOT_FOUND",
            status_code=status.HTTP_404_NOT_FOUND
        )


class ServiceException(AppException):
    """服务层错误（500）"""

    def __init__(self, message: str):
        super().__init__(
            message=message,
            error_code="SERVICE_ERROR",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


# ==================== 异常处理器 ====================

async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    """
    处理应用自定义异常

    Args:
        request: FastAPI请求对象
        exc: 应用异常

    Returns:
        JSONResponse: 标准错误响应
    """
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": exc.message,
            "error_code": exc.error_code,
            "timestamp": datetime.now().isoformat()
        }
    )


async def validation_exception_handler(
    request: Request,
    exc: ValidationError
) -> JSONResponse:
    """
    处理Pydantic验证错误

    Args:
        request: FastAPI请求对象
        exc: Pydantic验证错误

    Returns:
        JSONResponse: 标准错误响应
    """
    errors = exc.errors()
    error_messages = [
        f"{'.'.join(str(e['loc'][0]) for e in [err])}: {err['msg']}"
        for err in errors
    ]

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "success": False,
            "error": "请求数据验证失败",
            "error_code": "VALIDATION_ERROR",
            "detail": "; ".join(error_messages),
            "timestamp": datetime.now().isoformat()
        }
    )


async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    处理未捕获的通用异常

    Args:
        request: FastAPI请求对象
        exc: 通用异常

    Returns:
        JSONResponse: 标准错误响应
    """
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "error": "服务器内部错误",
            "error_code": "INTERNAL_ERROR",
            "detail": str(exc),
            "timestamp": datetime.now().isoformat()
        }
    )
