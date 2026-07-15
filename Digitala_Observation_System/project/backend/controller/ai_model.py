from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.orm import Session
from core.database import get_db, engine, SessionLocal
from core.security import get_current_admin_user
from models.user import User
from models.ai_model import AiModel
from dao.ai_model_dao import AiModelDao
from schemas.user import Response
import httpx
import json


def seed_default_models():
    """初始化默认模型配置（仅在没有模型时执行）"""
    db = SessionLocal()
    try:
        existing = db.query(AiModel).first()
        if existing:
            return  # 已有模型，不重复初始化

        default_models = [
            # Ollama 本地模型 - 无需API Key即可使用
            AiModel(
                name="DeepSeek-R1-8B (本地)",
                model_id="deepseek-r1:8b",
                provider="ollama",
                base_url="http://localhost:11434",
                api_key="ollama",
                temperature=0.7,
                max_tokens=8192,
                description="DeepSeek-R1推理模型本地版，通过Ollama运行，无需API Key。需先安装Ollama并拉取模型：ollama pull deepseek-r1:8b",
                is_default=True,
                is_active=True,
            ),
            AiModel(
                name="Qwen2.5-7B (本地)",
                model_id="qwen2.5:7b",
                provider="ollama",
                base_url="http://localhost:11434",
                api_key="ollama",
                temperature=0.7,
                max_tokens=8192,
                description="通义千问2.5开源版本地运行，通过Ollama运行。需先：ollama pull qwen2.5:7b",
                is_default=False,
                is_active=True,
            ),
            AiModel(
                name="Llama3.1-8B (本地)",
                model_id="llama3.1:8b",
                provider="ollama",
                base_url="http://localhost:11434",
                api_key="ollama",
                temperature=0.7,
                max_tokens=8192,
                description="Meta Llama3.1开源模型本地运行，通过Ollama运行。需先：ollama pull llama3.1:8b",
                is_default=False,
                is_active=True,
            ),
            # DeepSeek 云端API - 需要API Key
            AiModel(
                name="DeepSeek-V3 (云端)",
                model_id="deepseek-chat",
                provider="deepseek",
                base_url="https://api.deepseek.com",
                api_key="sk-your-deepseek-api-key",
                temperature=0.7,
                max_tokens=64000,
                description="DeepSeek最新对话模型，需在 https://platform.deepseek.com 获取API Key，新用户赠送500万tokens",
                is_default=False,
                is_active=False,
            ),
            AiModel(
                name="DeepSeek-R1 (云端)",
                model_id="deepseek-reasoner",
                provider="deepseek",
                base_url="https://api.deepseek.com",
                api_key="sk-your-deepseek-api-key",
                temperature=0.7,
                max_tokens=64000,
                description="DeepSeek推理模型云端版，擅长数学和逻辑推理。需在 https://platform.deepseek.com 获取API Key",
                is_default=False,
                is_active=False,
            ),
            # 通义千问云端API - 需要API Key
            AiModel(
                name="Qwen-Max (云端)",
                model_id="qwen-max",
                provider="qwen",
                base_url="https://dashscope.aliyuncs.com/compatible-mode",
                api_key="sk-your-qwen-api-key",
                temperature=0.7,
                max_tokens=32000,
                description="通义千问旗舰模型，需在 https://dashscope.console.aliyun.com 获取API Key，新用户赠送100万tokens",
                is_default=False,
                is_active=False,
            ),
            AiModel(
                name="Qwen-Plus (云端)",
                model_id="qwen-plus",
                provider="qwen",
                base_url="https://dashscope.aliyuncs.com/compatible-mode",
                api_key="sk-your-qwen-api-key",
                temperature=0.7,
                max_tokens=128000,
                description="通义千问性价比模型，支持128K长上下文。需在 https://dashscope.console.aliyun.com 获取API Key",
                is_default=False,
                is_active=False,
            ),
            # 智谱AI - 需要API Key
            AiModel(
                name="GLM-4-Flash (云端)",
                model_id="glm-4-flash",
                provider="zhipu",
                base_url="https://open.bigmodel.cn/api/paas",
                api_key="your-zhipu-api-key",
                temperature=0.7,
                max_tokens=128000,
                description="智谱AI免费模型，需在 https://open.bigmodel.cn 获取API Key，GLM-4-Flash完全免费",
                is_default=False,
                is_active=False,
            ),
        ]

        for m in default_models:
            db.add(m)
        db.commit()
        print(f"[初始化] 已创建 {len(default_models)} 个默认模型配置")
    except Exception as e:
        print(f"[初始化] 创建默认模型失败: {e}")
        db.rollback()
    finally:
        db.close()


# 应用启动时初始化
seed_default_models()

router = APIRouter(prefix="/api/admin/models", tags=["模型管理"])


# ===== Schemas =====
class ModelCreate(BaseModel):
    name: str
    model_id: str
    provider: str = "openai"
    base_url: str
    api_key: str
    temperature: float = 0.7
    max_tokens: int = 4096
    description: Optional[str] = None
    extra_config: Optional[str] = None
    is_default: bool = False

class ModelUpdate(BaseModel):
    name: Optional[str] = None
    model_id: Optional[str] = None
    provider: Optional[str] = None
    base_url: Optional[str] = None
    api_key: Optional[str] = None
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None
    description: Optional[str] = None
    extra_config: Optional[str] = None
    is_default: Optional[bool] = None
    is_active: Optional[bool] = None

class ModelTest(BaseModel):
    prompt: str = "你好，请用一句话介绍你自己。"


def mask_api_key(key: str) -> str:
    if not key or len(key) <= 8:
        return "****"
    return key[:4] + "****" + key[-4:]


def model_to_dict(m: AiModel, show_key: bool = False) -> dict:
    return {
        "id": m.id,
        "name": m.name,
        "model_id": m.model_id,
        "provider": m.provider,
        "base_url": m.base_url,
        "api_key": m.api_key if show_key else mask_api_key(m.api_key),
        "is_default": m.is_default,
        "is_active": m.is_active,
        "temperature": m.temperature,
        "max_tokens": m.max_tokens,
        "description": m.description,
        "extra_config": m.extra_config,
        "created_at": m.created_at.isoformat() if m.created_at else None,
        "updated_at": m.updated_at.isoformat() if m.updated_at else None,
    }


# ===== APIs =====
@router.get("", response_model=Response)
def list_models(
    active_only: bool = Query(False),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    models = AiModelDao.get_all(db, active_only=active_only)
    items = [model_to_dict(m) for m in models]
    return Response(code=200, message="success", data={"items": items, "total": len(items)})


@router.get("/default", response_model=Response)
def get_default_model(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    model = AiModelDao.get_default(db)
    if not model:
        return Response(code=404, message="未设置默认模型", data=None)
    return Response(code=200, message="success", data=model_to_dict(model, show_key=True))


@router.post("/init", response_model=Response)
def init_models(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """重新初始化默认模型配置（清除现有模型并重新创建）"""
    db.query(AiModel).delete()
    db.commit()
    seed_default_models()
    return Response(code=200, message="模型初始化完成", data=None)


@router.post("", response_model=Response)
def create_model(
    req: ModelCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    # 检查同名模型
    existing = db.query(AiModel).filter(AiModel.name == req.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="模型名称已存在")
    model = AiModelDao.create(
        db, name=req.name, model_id=req.model_id, provider=req.provider,
        base_url=req.base_url, api_key=req.api_key, temperature=req.temperature,
        max_tokens=req.max_tokens, description=req.description,
        extra_config=req.extra_config, is_default=req.is_default
    )
    return Response(code=200, message="创建成功", data=model_to_dict(model))


@router.put("/{model_id}", response_model=Response)
def update_model(
    model_id: int,
    req: ModelUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    model = AiModelDao.get_by_id(db, model_id)
    if not model:
        raise HTTPException(status_code=404, detail="模型不存在")
    kwargs = req.dict(exclude_none=True)
    updated = AiModelDao.update(db, model_id, **kwargs)
    return Response(code=200, message="更新成功", data=model_to_dict(updated))


@router.delete("/{model_id}", response_model=Response)
def delete_model(
    model_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    success = AiModelDao.delete(db, model_id)
    if not success:
        raise HTTPException(status_code=404, detail="模型不存在")
    return Response(code=200, message="删除成功", data=None)


@router.put("/{model_id}/default", response_model=Response)
def set_default_model(
    model_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    model = AiModelDao.set_default(db, model_id)
    if not model:
        raise HTTPException(status_code=404, detail="模型不存在")
    return Response(code=200, message="已设为默认模型", data=model_to_dict(model))


@router.post("/{model_id}/test", response_model=Response)
async def test_model(
    model_id: int,
    req: ModelTest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    model = AiModelDao.get_by_id(db, model_id)
    if not model:
        raise HTTPException(status_code=404, detail="模型不存在")

    base_url = model.base_url.rstrip("/")

    # Ollama 使用不同的API格式
    if model.provider == "ollama":
        url = f"{base_url}/api/chat"
        headers = {"Content-Type": "application/json"}
        payload = {
            "model": model.model_id,
            "messages": [{"role": "user", "content": req.prompt}],
            "stream": False,
            "options": {
                "temperature": model.temperature,
                "num_predict": min(model.max_tokens, 500),
            }
        }
    else:
        url = f"{base_url}/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {model.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": model.model_id,
            "messages": [{"role": "user", "content": req.prompt}],
            "temperature": model.temperature,
            "max_tokens": min(model.max_tokens, 500),
        }

        # 合并额外配置
        if model.extra_config:
            try:
                extra = json.loads(model.extra_config)
                if isinstance(extra, dict):
                    payload.update(extra)
            except json.JSONDecodeError:
                pass

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(url, headers=headers, json=payload)
            if resp.status_code == 200:
                data = resp.json()
                # Ollama 响应格式不同
                if model.provider == "ollama":
                    reply = data.get("message", {}).get("content", "")
                    return Response(code=200, message="连接成功", data={
                        "reply": reply,
                        "model": data.get("model", model.model_id),
                        "usage": {
                            "prompt_tokens": data.get("prompt_eval_count", 0),
                            "completion_tokens": data.get("eval_count", 0),
                            "total_tokens": data.get("prompt_eval_count", 0) + data.get("eval_count", 0),
                        }
                    })
                else:
                    reply = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                    usage = data.get("usage", {})
                    return Response(code=200, message="连接成功", data={
                        "reply": reply,
                        "model": data.get("model", model.model_id),
                        "usage": {
                            "prompt_tokens": usage.get("prompt_tokens", 0),
                            "completion_tokens": usage.get("completion_tokens", 0),
                            "total_tokens": usage.get("total_tokens", 0),
                        }
                    })
            else:
                error_detail = ""
                try:
                    err = resp.json()
                    error_detail = err.get("error", {}).get("message", resp.text[:200])
                except Exception:
                    error_detail = resp.text[:200]
                return Response(code=resp.status_code, message=f"连接失败: {error_detail}", data=None)
    except httpx.ConnectError:
        return Response(code=500, message="连接失败: 无法连接到API地址，请检查base_url是否正确", data=None)
    except httpx.TimeoutException:
        return Response(code=500, message="连接超时: 服务器未在30秒内响应", data=None)
    except Exception as e:
        return Response(code=500, message=f"测试失败: {str(e)[:200]}", data=None)


# ===== 用户端API =====
user_router = APIRouter(prefix="/api/models", tags=["用户端-模型"])


@user_router.get("", response_model=Response)
def user_list_models(
    db: Session = Depends(get_db),
):
    """用户端获取已启用的模型列表（不含API Key等敏感信息）"""
    models = AiModelDao.get_all(db, active_only=True)
    items = [{
        "id": m.id,
        "name": m.name,
        "model_id": m.model_id,
        "provider": m.provider,
        "is_default": m.is_default,
        "temperature": m.temperature,
        "max_tokens": m.max_tokens,
        "description": m.description,
    } for m in models]
    return Response(code=200, message="success", data={"items": items, "total": len(items)})


@user_router.get("/default", response_model=Response)
def user_get_default_model(db: Session = Depends(get_db)):
    """用户端获取默认模型"""
    model = AiModelDao.get_default(db)
    if not model:
        return Response(code=404, message="未设置默认模型", data=None)
    return Response(code=200, message="success", data={
        "id": model.id,
        "name": model.name,
        "model_id": model.model_id,
        "provider": model.provider,
        "is_default": model.is_default,
        "temperature": model.temperature,
        "max_tokens": model.max_tokens,
        "description": model.description,
    })


@user_router.post("/chat", response_model=Response)
async def user_chat_with_model(
    model_id: int,
    prompt: str,
    db: Session = Depends(get_db),
):
    """用户端使用指定模型进行对话"""
    model = AiModelDao.get_by_id(db, model_id)
    if not model or not model.is_active:
        raise HTTPException(status_code=404, detail="模型不存在或未启用")

    base_url = model.base_url.rstrip("/")

    if model.provider == "ollama":
        url = f"{base_url}/api/chat"
        headers = {"Content-Type": "application/json"}
        payload = {
            "model": model.model_id,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
            "options": {"temperature": model.temperature}
        }
    else:
        url = f"{base_url}/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {model.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": model.model_id,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": model.temperature,
            "max_tokens": model.max_tokens,
        }
        if model.extra_config:
            try:
                extra = json.loads(model.extra_config)
                if isinstance(extra, dict):
                    payload.update(extra)
            except json.JSONDecodeError:
                pass

    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(url, headers=headers, json=payload)
            if resp.status_code == 200:
                data = resp.json()
                if model.provider == "ollama":
                    reply = data.get("message", {}).get("content", "")
                else:
                    reply = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                return Response(code=200, message="success", data={"reply": reply})
            else:
                try:
                    err = resp.json()
                    error_msg = err.get("error", {}).get("message", resp.text[:200])
                except Exception:
                    error_msg = resp.text[:200]
                return Response(code=resp.status_code, message=f"模型调用失败: {error_msg}", data=None)
    except httpx.ConnectError:
        return Response(code=500, message="连接失败: 无法连接到模型服务", data=None)
    except httpx.TimeoutException:
        return Response(code=500, message="连接超时", data=None)
    except Exception as e:
        return Response(code=500, message=f"调用失败: {str(e)[:200]}", data=None)


# ===== AI 辅助生成技能 API =====
class SkillGenerateRequest(BaseModel):
    """AI生成技能请求"""
    skill_type: str  # function_call / mcp / skill
    description: str  # 自然语言描述
    api_doc: Optional[str] = None  # API文档内容（可选）
    model_id: Optional[int] = None  # 指定使用的模型ID，不传则用默认模型


async def _call_ai_model(db: Session, model_id: Optional[int], system_prompt: str, user_prompt: str) -> str:
    """调用AI模型的通用方法"""
    if model_id:
        model = AiModelDao.get_by_id(db, model_id)
    else:
        model = AiModelDao.get_default(db)

    if not model or not model.is_active:
        raise HTTPException(status_code=400, detail="没有可用的AI模型，请先在模型管理中配置并启用模型")

    base_url = model.base_url.rstrip("/")

    if model.provider == "ollama":
        url = f"{base_url}/api/chat"
        headers = {"Content-Type": "application/json"}
        payload = {
            "model": model.model_id,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "stream": False,
            "options": {"temperature": 0.3, "num_predict": model.max_tokens}
        }
    else:
        url = f"{base_url}/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {model.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": model.model_id,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": 0.3,
            "max_tokens": model.max_tokens,
        }
        if model.extra_config:
            try:
                extra = json.loads(model.extra_config)
                if isinstance(extra, dict):
                    payload.update(extra)
            except json.JSONDecodeError:
                pass

    async with httpx.AsyncClient(timeout=120.0) as client:
        resp = await client.post(url, headers=headers, json=payload)
        if resp.status_code == 200:
            data = resp.json()
            if model.provider == "ollama":
                return data.get("message", {}).get("content", "")
            else:
                return data.get("choices", [{}])[0].get("message", {}).get("content", "")
        else:
            try:
                err = resp.json()
                error_msg = err.get("error", {}).get("message", resp.text[:200])
            except Exception:
                error_msg = resp.text[:200]
            raise HTTPException(status_code=resp.status_code, detail=f"AI模型调用失败: {error_msg}")


@router.post("/ai/generate-skill", response_model=Response)
async def ai_generate_skill(
    req: SkillGenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """使用AI模型生成技能参数"""
    skill_type = req.skill_type
    description = req.description
    api_doc = req.api_doc

    # 根据技能类型构建不同的系统提示词
    if skill_type == "function_call":
        system_prompt = """你是一个专业的Python函数生成器。根据用户的描述和API文档，生成一个可以在沙箱环境中运行的Python函数。

要求：
1. 函数必须包含完整的类型注解
2. 函数必须有详细的docstring说明
3. 如果涉及HTTP请求，使用requests库
4. 如果涉及JSON处理，使用json库
5. 函数应该包含完善的错误处理
6. 返回值应该是字典格式

请严格按照以下JSON格式输出，不要输出任何其他内容：
{
  "name": "函数名称（英文，下划线命名法）",
  "description": "技能的详细描述",
  "code": "完整的Python函数代码",
  "parameters": {
    "type": "object",
    "properties": {
      "参数名": {"type": "参数类型", "description": "参数说明"}
    },
    "required": ["必填参数列表"]
  },
  "dependencies": "依赖包列表，每行一个，格式：包名==版本号"
}"""

        user_prompt = f"请根据以下描述生成一个Function Call技能：\n\n{description}"
        if api_doc:
            user_prompt += f"\n\n以下是相关的API文档：\n{api_doc}"

    elif skill_type == "mcp":
        system_prompt = """你是一个MCP（Model Context Protocol）工具配置专家。根据用户的描述，生成MCP工具的配置参数。

请严格按照以下JSON格式输出，不要输出任何其他内容：
{
  "name": "工具名称（英文，下划线命名法）",
  "description": "工具的详细描述",
  "mcpServerUrl": "MCP服务地址",
  "mcpToolName": "MCP工具名称",
  "mcpTransport": "传输方式（stdio/sse/streamable_http）",
  "mcpAuth": "认证信息JSON（如需要）",
  "parameters": {
    "type": "object",
    "properties": {
      "参数名": {"type": "参数类型", "description": "参数说明"}
    },
    "required": ["必填参数列表"]
  }
}"""

        user_prompt = f"请根据以下描述生成一个MCP技能配置：\n\n{description}"
        if api_doc:
            user_prompt += f"\n\n以下是相关的API文档：\n{api_doc}"

    elif skill_type == "skill":
        system_prompt = """你是一个技能文档生成专家。根据用户的描述，生成一个skill.md格式的技能文档。

请严格按照以下JSON格式输出，不要输出任何其他内容：
{
  "name": "技能名称（英文，下划线命名法）",
  "description": "技能的详细描述",
  "skillMd": "完整的Markdown格式技能文档内容"
}"""

        user_prompt = f"请根据以下描述生成一个Skill技能文档：\n\n{description}"
        if api_doc:
            user_prompt += f"\n\n以下是相关的参考文档：\n{api_doc}"
    else:
        raise HTTPException(status_code=400, detail=f"不支持的技能类型: {skill_type}")

    try:
        ai_result = await _call_ai_model(db, req.model_id, system_prompt, user_prompt)

        # 尝试解析AI返回的JSON
        # 处理可能的markdown代码块包裹
        json_str = ai_result.strip()
        if json_str.startswith("```"):
            lines = json_str.split("\n")
            json_str = "\n".join(lines[1:-1])

        try:
            parsed = json.loads(json_str)
        except json.JSONDecodeError:
            # 尝试提取JSON部分
            import re
            json_match = re.search(r'\{[\s\S]*\}', json_str)
            if json_match:
                parsed = json.loads(json_match.group())
            else:
                return Response(code=500, message="AI返回的内容无法解析为JSON，请重试", data={"raw": ai_result})

        return Response(code=200, message="生成成功", data=parsed)

    except HTTPException:
        raise
    except json.JSONDecodeError:
        return Response(code=500, message="AI返回的内容格式错误，请重试", data={"raw": ai_result})
    except Exception as e:
        return Response(code=500, message=f"生成失败: {str(e)[:200]}", data=None)


@router.post("/ai/generate-description", response_model=Response)
async def ai_generate_description(
    req: SkillGenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """使用AI模型生成技能描述"""
    system_prompt = """你是一个技能描述生成专家。根据用户提供的技能信息，生成一段简洁、准确的技能描述。
描述应该包含：1. 技能的核心功能 2. 适用场景 3. 输入输出说明（如适用）
请直接输出描述文本，不要包含其他内容。"""

    user_prompt = f"请为以下技能生成描述：\n\n技能类型：{req.skill_type}\n技能信息：{req.description}"
    if req.api_doc:
        user_prompt += f"\n\n参考文档：\n{req.api_doc}"

    try:
        ai_result = await _call_ai_model(db, req.model_id, system_prompt, user_prompt)
        return Response(code=200, message="生成成功", data={"description": ai_result.strip()})
    except HTTPException:
        raise
    except Exception as e:
        return Response(code=500, message=f"生成失败: {str(e)[:200]}", data=None)


class SystemPromptGenerateRequest(BaseModel):
    """AI生成系统提示词请求"""
    employee_name: str
    model_id: Optional[int] = None
    skills: list = []
    skill_details: Optional[list] = None


@router.post("/ai/generate-system-prompt", response_model=Response)
async def ai_generate_system_prompt(
    req: SystemPromptGenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    """使用AI模型生成数字员工的系统提示词"""
    skill_info = ""
    if req.skill_details:
        for s in req.skill_details:
            skill_info += f"- {s.get('name', '')}({s.get('type', '')}): {s.get('description', '')}\n"
    elif req.skills:
        skill_info = "技能列表：" + "、".join(req.skills)

    system_prompt = """你是一个AI助手系统提示词设计专家。根据用户提供的数字员工信息，生成一段专业、完整的系统提示词。
提示词应该包含：1. 角色定义和身份说明 2. 核心能力和职责 3. 技能使用指引 4. 回复风格和约束
请直接输出系统提示词文本，不要包含其他内容。"""

    user_prompt = f"请为以下数字员工生成系统提示词：\n\n员工名称：{req.employee_name}\n{skill_info}"

    try:
        ai_result = await _call_ai_model(db, req.model_id, system_prompt, user_prompt)
        return Response(code=200, message="生成成功", data={"system_prompt": ai_result.strip()})
    except HTTPException:
        raise
    except Exception as e:
        return Response(code=500, message=f"生成失败: {str(e)[:200]}", data=None)
