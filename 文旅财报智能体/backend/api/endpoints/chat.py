"""
智能问数API端点

提供自然语言对话接口，让用户用自然语言查询文旅公司信息。
支持多轮对话和3-Agent架构（Router + Finance + Market）。
"""

from fastapi import APIRouter, Depends
import sys
from pathlib import Path
from typing import Annotated, Union

# 添加backend到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from api.models import ChatRequest, ChatResponse
from api.exceptions import ServiceException


# 创建全局服务实例
_multi_agent_service: Union["MultiAgentChatService", None] = None


def get_multi_agent_service():
    """获取多Agent服务实例"""
    global _multi_agent_service
    if _multi_agent_service is None:
        from core.agent.multi_agent_service import MultiAgentChatService
        _multi_agent_service = MultiAgentChatService()
    return _multi_agent_service


router = APIRouter(prefix="/chat", tags=["智能问数"])


@router.post(
    "",
    response_model=ChatResponse,
    summary="智能对话",
    description="通过自然语言与智能体对话，查询文旅公司财务和经营信息。支持多轮对话。"
)
async def chat(
    request: ChatRequest,
    service: Annotated["MultiAgentChatService", Depends(get_multi_agent_service)]
) -> ChatResponse:
    """
    智能对话接口（3-Agent架构）

    支持的查询类型：
    - 财务分析："黄山旅游2024年的营收是多少？"
    - 财务分析："对比黄山和峨眉山的净利润"
    - 财务分析："中青旅的ESG表现如何？"
    - 行情分析："黄山旅游最近的股价走势怎么样？"
    - 行情分析："峨眉山A今天的收盘价是多少？"
    - 列表查询："支持哪些公司？"

    Args:
        request: 对话请求，包含用户消息和可选会话ID

    Returns:
        ChatResponse: 智能体回复，包含session_id用于多轮对话
    """
    try:
        result = service.chat(
            user_message=request.message,
            session_id=request.session_id
        )
        return ChatResponse(
            reply=result["reply"],
            session_id=result["session_id"]
        )

    except ValueError as e:
        # API密钥未配置
        if "ZHIPUAI_API_KEY" in str(e):
            return ChatResponse(
                reply="智能对话功能需要配置智谱AI API密钥。请在后端目录创建 .env 文件并添加：\n\n"
                     "ZHIPUAI_API_KEY=your_api_key_here\n\n"
                     "您可以前往 https://open.bigmodel.cn/ 获取API密钥。\n\n"
                     "当前可用功能：\n"
                     "- 投资者决策支持\n"
                     "- 企业管理者诊断\n"
                     "- 监管机构监控\n"
                     "- ESG分析",
                session_id=request.session_id or "mock"
            )
        raise ServiceException(f"处理对话请求时出错：{str(e)}")

    except Exception as e:
        raise ServiceException(
            f"处理对话请求时出错：{str(e)}"
        )
