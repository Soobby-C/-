from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.orm import Session
from core.database import get_db
from core.security import get_current_admin_user, get_current_user_id
from models.user import User
from models.digital_employee import Skill, DigitalEmployee
from models.ai_model import AiModel
from dao.digital_employee_dao import SkillDao, DigitalEmployeeDao
from dao.ai_model_dao import AiModelDao
from schemas.user import Response
import httpx
import json
import re


router = APIRouter(prefix="/api/admin", tags=["数字员工管理"])
user_router = APIRouter(prefix="/api/chat", tags=["用户端-数字员工"])


# ===== 真实天气查询（Open-Meteo 免费API，无需Key） =====

# 天气状况代码映射（WMO Weather Code）
WMO_WEATHER_CODES = {
    0: "晴朗", 1: "大致晴朗", 2: "局部多云", 3: "阴天",
    45: "雾", 48: "雾凇",
    51: "小毛毛雨", 53: "中毛毛雨", 55: "大毛毛雨",
    56: "冻毛毛雨", 57: "强冻毛毛雨",
    61: "小雨", 63: "中雨", 65: "大雨",
    66: "冻雨", 67: "强冻雨",
    71: "小雪", 73: "中雪", 75: "大雪",
    77: "雪粒",
    80: "阵雨", 81: "中阵雨", 82: "强阵雨",
    85: "阵雪", 86: "强阵雪",
    95: "雷暴", 96: "雷暴伴冰雹", 99: "强雷暴伴冰雹",
}

# 风向角度转中文方位
def _wind_dir(deg):
    if deg is None:
        return "暂无数据"
    dirs = ["北", "东北偏北", "东北", "东北偏东", "东", "东南偏东", "东南", "东南偏南",
            "南", "西南偏南", "西南", "西南偏西", "西", "西北偏西", "西北", "西北偏北"]
    return dirs[int((deg + 11.25) / 22.5) % 16]


async def query_real_weather(city_name: str) -> dict:
    """
    查询真实天气数据
    1. 使用 Open-Meteo Geocoding API 将城市名转为坐标
    2. 使用 Open-Meteo Forecast API 获取天气数据
    返回结构化天气数据 dict
    """
    result = {"success": False, "city": city_name, "error": None, "data": None}

    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            # 步骤1：地理编码 - 城市名 -> 坐标
            geo_url = "https://geocoding-api.open-meteo.com/v1/search"
            geo_params = {
                "name": city_name,
                "count": 1,
                "language": "zh",
                "format": "json",
            }
            geo_resp = await client.get(geo_url, params=geo_params)
            geo_resp.raise_for_status()
            geo_data = geo_resp.json()

            if not geo_data.get("results"):
                result["error"] = f"未找到城市：{city_name}"
                return result

            location = geo_data["results"][0]
            lat = location["latitude"]
            lon = location["longitude"]
            resolved_name = location.get("name", city_name)
            country = location.get("country", "")
            admin1 = location.get("admin1", "")
            result["city"] = f"{resolved_name}" + (f"，{admin1}" if admin1 else "") + (f"，{country}" if country else "")

            # 步骤2：获取天气预报
            forecast_url = "https://api.open-meteo.com/v1/forecast"
            forecast_params = {
                "latitude": lat,
                "longitude": lon,
                "current": [
                    "temperature_2m", "relative_humidity_2m", "weather_code",
                    "wind_speed_10m", "wind_direction_10m"
                ],
                "daily": ["sunrise", "sunset"],
                "timezone": "auto",
                "forecast_days": 1,
            }
            fc_resp = await client.get(forecast_url, params=forecast_params)
            fc_resp.raise_for_status()
            fc_data = fc_resp.json()

            current = fc_data.get("current", {})
            daily = fc_data.get("daily", {})

            weather_code = current.get("weather_code")
            weather_desc = WMO_WEATHER_CODES.get(weather_code, "未知")

            # 风力等级估算（基于风速 m/s）
            wind_speed = current.get("wind_speed_10m")
            wind_dir_deg = current.get("wind_direction_10m")
            wind_dir_str = _wind_dir(wind_dir_deg)
            if wind_speed is not None:
                if wind_speed < 0.3:
                    wind_level = "无风"
                elif wind_speed < 1.6:
                    wind_level = "1级 软风"
                elif wind_speed < 3.4:
                    wind_level = "2级 轻风"
                elif wind_speed < 5.5:
                    wind_level = "3级 微风"
                elif wind_speed < 8.0:
                    wind_level = "4级 和风"
                elif wind_speed < 10.8:
                    wind_level = "5级 清风"
                elif wind_speed < 13.9:
                    wind_level = "6级 强风"
                elif wind_speed < 17.2:
                    wind_level = "7级 疾风"
                else:
                    wind_level = "8级以上 大风"
                wind_str = f"{wind_dir_str} {wind_speed}m/s（{wind_level}）"
            else:
                wind_str = "暂无数据"

            # 日出日落时间（本地时区）
            sunrise = daily.get("sunrise", ["暂无数据"])[0] if daily.get("sunrise") else "暂无数据"
            sunset = daily.get("sunset", ["暂无数据"])[0] if daily.get("sunset") else "暂无数据"
            # 格式化时间：2026-06-17T06:12 -> 06:12
            if isinstance(sunrise, str) and "T" in sunrise:
                sunrise = sunrise.split("T")[1][:5]
            if isinstance(sunset, str) and "T" in sunset:
                sunset = sunset.split("T")[1][:5]

            result["success"] = True
            result["data"] = {
                "city": result["city"],
                "temperature": current.get("temperature_2m"),
                "weather_desc": weather_desc,
                "humidity": current.get("relative_humidity_2m"),
                "wind": wind_str,
                "sunrise": sunrise,
                "sunset": sunset,
                "weather_code": weather_code,
            }
            return result

    except httpx.HTTPError as e:
        result["error"] = f"天气服务请求失败：{str(e)[:100]}"
        return result
    except Exception as e:
        result["error"] = f"查询天气时出错：{str(e)[:100]}"
        return result


def extract_city_from_message(message: str) -> Optional[str]:
    """从用户消息中提取城市名"""
    if not message:
        return None
    msg = message.strip()

    # 常见问法模式
    patterns = [
        r"(?:查询|查看|告诉我|了解|获取)?(.{1,8}?(?:市|县|区|镇|村))[的]?(?:天气|气温|天气情况)",
        r"(?:天气|气温|天气情况)[是怎么样]?[的]?(.{1,8}?(?:市|县|区))",
        r"(.{1,8}?(?:市|县|区))[的]?天气",
        r"(.{2,6}?)(?:的)?天气[怎么样|如何|情况]",
        r"天气[怎么样|如何|情况](.{2,6}?)",
    ]
    for pattern in patterns:
        match = re.search(pattern, msg)
        if match:
            city = match.group(1).strip()
            if city:
                return city

    # 直接是城市名（2-6个中文字符，或包含"市/县"）
    if 2 <= len(msg) <= 8 and re.match(r"^[\u4e00-\u9fa5]{2,}$", msg):
        return msg

    # 包含"市"的简单提取
    city_match = re.search(r"([\u4e00-\u9fa5]{2,6}市)", msg)
    if city_match:
        return city_match.group(1)

    # 兜底：去掉常见前缀后取剩余文本
    cleaned = re.sub(r"^(请问|帮我|请|麻烦|我想|我要|查询|查看|了解|获取|知道|告诉)[一下]?", "", msg)
    cleaned = re.sub(r"(的|了)?(天气|气温|天气情况|天气状况)[怎么样如何?？]?$", "", cleaned)
    cleaned = cleaned.strip()
    if 2 <= len(cleaned) <= 8:
        return cleaned

    return None


def format_weather_data_for_ai(weather_result: dict, user_message: str) -> str:
    """将真实天气数据格式化为给AI的上下文，让AI据此生成统一格式回复"""
    if not weather_result.get("success"):
        return f"【天气查询失败】{weather_result.get('error', '未知错误')}，请告知用户暂时无法获取天气数据，建议稍后再试。"

    d = weather_result["data"]
    return f"""【真实天气数据已获取，请严格基于以下数据按指定格式回复，不要编造任何数值】

城市：{d['city']}
温度：{d['temperature']}°C
天气状况：{d['weather_desc']}
相对湿度：{d['humidity']}%
风力风向：{d['wind']}
日出时间：{d['sunrise']}
日落时间：{d['sunset']}

请严格使用以下格式回复（所有数值必须使用上面的真实数据，不要修改）：

当前{d['city']}的天气如下：

- 🌡️ **温度**：{d['temperature']}°C
- ⛅ **天气状况**：{d['weather_desc']}
- 💧 **相对湿度**：{d['humidity']}%
- 🌬️ **风力风向**：{d['wind']}
- 🌅 **日出时间**：{d['sunrise']}
- 🌇 **日落时间**：{d['sunset']}

生活建议：
（根据以上天气状况给出1-2句贴心提示，例如温度高低建议穿衣、是否有雨建议带伞等）"""


# ===== Schemas =====
class SkillCreate(BaseModel):
    name: str
    type: str = "function_call"
    description: Optional[str] = None
    enabled: bool = True
    language: Optional[str] = "python"
    code: Optional[str] = None
    parameters: Optional[str] = None
    dependencies: Optional[str] = None
    mcp_server_url: Optional[str] = None
    mcp_tool_name: Optional[str] = None
    mcp_transport: Optional[str] = "sse"
    mcp_auth: Optional[str] = None
    skill_md: Optional[str] = None

class SkillUpdate(BaseModel):
    name: Optional[str] = None
    type: Optional[str] = None
    description: Optional[str] = None
    enabled: Optional[bool] = None
    language: Optional[str] = None
    code: Optional[str] = None
    parameters: Optional[str] = None
    dependencies: Optional[str] = None
    mcp_server_url: Optional[str] = None
    mcp_tool_name: Optional[str] = None
    mcp_transport: Optional[str] = None
    mcp_auth: Optional[str] = None
    skill_md: Optional[str] = None

class EmployeeCreate(BaseModel):
    name: str
    model_id: Optional[int] = None
    model_name: Optional[str] = None
    model_provider: Optional[str] = None
    icon: Optional[str] = "smart_toy"
    system_prompt: Optional[str] = None
    skills: Optional[str] = None  # 逗号分隔的技能名称
    active: Optional[bool] = False

class EmployeeUpdate(BaseModel):
    name: Optional[str] = None
    model_id: Optional[int] = None
    model_name: Optional[str] = None
    model_provider: Optional[str] = None
    icon: Optional[str] = None
    system_prompt: Optional[str] = None
    skills: Optional[str] = None
    active: Optional[bool] = None


def skill_to_dict(s: Skill) -> dict:
    return {
        "id": s.id,
        "name": s.name,
        "type": s.type,
        "description": s.description,
        "enabled": s.enabled,
        "language": s.language,
        "code": s.code,
        "parameters": s.parameters,
        "dependencies": s.dependencies,
        "mcpServerUrl": s.mcp_server_url,
        "mcpToolName": s.mcp_tool_name,
        "mcpTransport": s.mcp_transport,
        "mcpAuth": s.mcp_auth,
        "skillMd": s.skill_md,
        "invocations": s.invocations,
        "latency": s.latency,
        "created_at": s.created_at.isoformat() if s.created_at else None,
        "updated_at": s.updated_at.isoformat() if s.updated_at else None,
    }


def employee_to_dict(e: DigitalEmployee) -> dict:
    return {
        "id": e.id,
        "name": e.name,
        "model_id": e.model_id,
        "model_name": e.model_name,
        "model_provider": e.model_provider,
        "icon": e.icon,
        "systemPrompt": e.system_prompt,
        "skills": e.skills.split(",") if e.skills else [],
        "active": e.active,
        "calls": e.calls,
        "successRate": e.success_rate,
        "created_at": e.created_at.isoformat() if e.created_at else None,
        "updated_at": e.updated_at.isoformat() if e.updated_at else None,
    }


# ===== 技能 API =====
@router.get("/skills", response_model=Response)
def list_skills(
    enabled_only: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    skills = SkillDao.get_all(db, enabled_only=enabled_only)
    items = [skill_to_dict(s) for s in skills]
    return Response(code=200, message="success", data={"items": items, "total": len(items)})


@router.get("/skills/{skill_id}", response_model=Response)
def get_skill(
    skill_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    skill = SkillDao.get_by_id(db, skill_id)
    if not skill:
        raise HTTPException(status_code=404, detail="技能不存在")
    return Response(code=200, message="success", data=skill_to_dict(skill))


@router.post("/skills", response_model=Response)
def create_skill(
    req: SkillCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    existing = SkillDao.get_by_name(db, req.name)
    if existing:
        raise HTTPException(status_code=400, detail="技能名称已存在")
    skill = SkillDao.create(db, **req.dict())
    return Response(code=200, message="创建成功", data=skill_to_dict(skill))


@router.put("/skills/{skill_id}", response_model=Response)
def update_skill(
    skill_id: int,
    req: SkillUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    skill = SkillDao.get_by_id(db, skill_id)
    if not skill:
        raise HTTPException(status_code=404, detail="技能不存在")
    kwargs = req.dict(exclude_none=True)
    updated = SkillDao.update(db, skill_id, **kwargs)
    return Response(code=200, message="更新成功", data=skill_to_dict(updated))


@router.delete("/skills/{skill_id}", response_model=Response)
def delete_skill(
    skill_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    success = SkillDao.delete(db, skill_id)
    if not success:
        raise HTTPException(status_code=404, detail="技能不存在")
    return Response(code=200, message="删除成功", data=None)


# ===== 数字员工 API =====
@router.get("/employees", response_model=Response)
def list_employees(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    employees = DigitalEmployeeDao.get_all(db)
    items = [employee_to_dict(e) for e in employees]
    return Response(code=200, message="success", data={"items": items, "total": len(items)})


@router.get("/employees/{employee_id}", response_model=Response)
def get_employee(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    employee = DigitalEmployeeDao.get_by_id(db, employee_id)
    if not employee:
        raise HTTPException(status_code=404, detail="数字员工不存在")
    return Response(code=200, message="success", data=employee_to_dict(employee))


@router.post("/employees", response_model=Response)
def create_employee(
    req: EmployeeCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    employee = DigitalEmployeeDao.create(db, **req.dict())
    return Response(code=200, message="创建成功", data=employee_to_dict(employee))


@router.put("/employees/{employee_id}", response_model=Response)
def update_employee(
    employee_id: int,
    req: EmployeeUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    employee = DigitalEmployeeDao.get_by_id(db, employee_id)
    if not employee:
        raise HTTPException(status_code=404, detail="数字员工不存在")
    kwargs = req.dict(exclude_none=True)
    updated = DigitalEmployeeDao.update(db, employee_id, **kwargs)
    return Response(code=200, message="更新成功", data=employee_to_dict(updated))


@router.delete("/employees/{employee_id}", response_model=Response)
def delete_employee(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
):
    success = DigitalEmployeeDao.delete(db, employee_id)
    if not success:
        raise HTTPException(status_code=404, detail="数字员工不存在")
    return Response(code=200, message="删除成功", data=None)


# ===== 用户端 API =====

class EmployeeChatRequest(BaseModel):
    employee_id: int
    message: str
    room_id: Optional[int] = None


@user_router.get("/digital-employees", response_model=Response)
def get_available_employees(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    """用户端获取可用的数字员工列表"""
    employees = DigitalEmployeeDao.get_all(db)
    items = [employee_to_dict(e) for e in employees]
    return Response(code=200, message="success", data={"items": items})


@user_router.post("/digital-employees/chat", response_class=StreamingResponse)
async def chat_with_employee(
    req: EmployeeChatRequest,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    """用户端与数字员工对话（流式响应）"""
    employee = DigitalEmployeeDao.get_by_id(db, req.employee_id)
    if not employee:
        raise HTTPException(status_code=404, detail="数字员工不存在")

    # 获取数字员工关联的AI模型
    model = None
    if employee.model_id:
        model = AiModelDao.get_by_id(db, employee.model_id)
    if not model:
        model = AiModelDao.get_default(db)
    if not model or not model.is_active:
        raise HTTPException(status_code=400, detail="数字员工关联的AI模型不可用")

    # 构建消息列表
    skill_names = employee.skills.split(",") if employee.skills else []
    skill_descriptions = []
    for sname in skill_names:
        s = SkillDao.get_by_name(db, sname.strip())
        if s:
            skill_descriptions.append(f"- {s.name}({s.type}): {s.description or '无描述'}")

    system_prompt = employee.system_prompt or f"你是数字员工{employee.name}。"
    if skill_descriptions:
        system_prompt += f"\n\n你具备以下技能：\n" + "\n".join(skill_descriptions)

    # 根据技能注入统一的回复格式要求
    skill_names_normalized = [s.strip().lower() for s in skill_names]
    weather_keywords = ["weather", "天气查询", "天气", "tianqi"]
    employee_name_lower = (employee.name or "").lower()

    def _is_weather_employee():
        # 检查技能名
        for s in skill_names_normalized:
            for kw in weather_keywords:
                if kw in s or s in kw:
                    return True
        # 检查员工名
        for kw in weather_keywords:
            if kw in employee_name_lower:
                return True
        return False

    is_weather_employee = _is_weather_employee()

    # 如果是天气查询员工，先调用真实天气API获取数据
    weather_context = None
    weather_result = None
    city_name = None
    if is_weather_employee:
        city_name = extract_city_from_message(req.message)
        if city_name:
            weather_result = await query_real_weather(city_name)
            weather_context = format_weather_data_for_ai(weather_result, req.message)
        else:
            weather_context = "【提示】未能从用户消息中识别出城市名。请礼貌地请用户提供具体城市名，例如'成都天气'或'查询北京天气'。"

    if is_weather_employee:
        system_prompt += "\n\n你是天气查询助手，必须基于真实的天气数据回复，严禁编造任何天气数值。"
        if weather_context:
            system_prompt += "\n\n" + weather_context

    # 天气助手：直接生成固定格式回复，不依赖AI自由发挥（仅生活建议部分调用AI）
    if is_weather_employee and weather_result and weather_result.get("success"):
        d = weather_result["data"]
        # 构建固定格式的前半部分
        fixed_header = f"""当前{d['city']}的天气如下：

- 🌡️ **温度**：{d['temperature']}°C
- ⛅ **天气状况**：{d['weather_desc']}
- 💧 **相对湿度**：{d['humidity']}%
- 🌬️ **风力风向**：{d['wind']}
- 🌅 **日出时间**：{d['sunrise']}
- 🌇 **日落时间**：{d['sunset']}

生活建议：
"""
        # 让AI只生成生活建议（1-2句）
        advice_messages = [
            {"role": "system", "content": f"请根据以下天气数据给出1-2句简短的生活建议（穿衣、带伞等），只输出建议内容，不要重复天气数据：温度{d['temperature']}°C，天气{d['weather_desc']}，湿度{d['humidity']}%，风力{d['wind']}"},
            {"role": "user", "content": req.message},
        ]

        async def stream_weather_response():
            try:
                # 先发送固定格式头部
                yield f"data: {json.dumps({'content': fixed_header}, ensure_ascii=False)}\n\n"
                # 调用AI生成生活建议
                if model.provider == "ollama":
                    url = f"{base_url}/api/chat"
                    headers = {"Content-Type": "application/json"}
                    payload = {
                        "model": model.model_id,
                        "messages": advice_messages,
                        "stream": True,
                        "options": {"temperature": 0.7, "num_predict": 200}
                    }
                    async with httpx.AsyncClient(timeout=60.0) as client:
                        async with client.stream("POST", url, headers=headers, json=payload) as resp:
                            async for line in resp.aiter_lines():
                                if line.strip():
                                    try:
                                        data = json.loads(line)
                                        content = data.get("message", {}).get("content", "")
                                        if content:
                                            yield f"data: {json.dumps({'content': content}, ensure_ascii=False)}\n\n"
                                        if data.get("done", False):
                                            yield f"data: {json.dumps({'done': True}, ensure_ascii=False)}\n\n"
                                    except (json.JSONDecodeError, KeyError):
                                        continue
                else:
                    url = f"{base_url}/v1/chat/completions"
                    headers = {"Authorization": f"Bearer {model.api_key}", "Content-Type": "application/json"}
                    payload = {
                        "model": model.model_id,
                        "messages": advice_messages,
                        "stream": True,
                        "temperature": 0.7,
                        "max_tokens": 200,
                    }
                    async with httpx.AsyncClient(timeout=60.0) as client:
                        async with client.stream("POST", url, headers=headers, json=payload) as resp:
                            async for line in resp.aiter_lines():
                                if line.startswith("data: ") and line != "data: [DONE]":
                                    try:
                                        data = json.loads(line[6:])
                                        content = data.get("choices", [{}])[0].get("delta", {}).get("content", "")
                                        if content:
                                            yield f"data: {json.dumps({'content': content}, ensure_ascii=False)}\n\n"
                                    except (json.JSONDecodeError, IndexError, KeyError):
                                        continue
                yield f"data: {json.dumps({'done': True}, ensure_ascii=False)}\n\n"
            except Exception as e:
                # 如果AI生成建议失败，至少返回固定格式
                yield f"data: {json.dumps({'content': '请注意天气变化，合理安排出行。'}, ensure_ascii=False)}\n\n"
                yield f"data: {json.dumps({'done': True}, ensure_ascii=False)}\n\n"

        return StreamingResponse(stream_weather_response(), media_type="text/event-stream")

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": req.message},
    ]

    base_url = model.base_url.rstrip("/")

    async def stream_response():
        try:
            if model.provider == "ollama":
                url = f"{base_url}/api/chat"
                headers = {"Content-Type": "application/json"}
                payload = {
                    "model": model.model_id,
                    "messages": messages,
                    "stream": True,
                    "options": {"temperature": 0.7, "num_predict": model.max_tokens}
                }
                async with httpx.AsyncClient(timeout=120.0) as client:
                    async with client.stream("POST", url, headers=headers, json=payload) as resp:
                        async for line in resp.aiter_lines():
                            if line.strip():
                                try:
                                    data = json.loads(line)
                                    content = data.get("message", {}).get("content", "")
                                    if content:
                                        yield f"data: {json.dumps({'content': content}, ensure_ascii=False)}\n\n"
                                    if data.get("done", False):
                                        yield f"data: {json.dumps({'done': True}, ensure_ascii=False)}\n\n"
                                except json.JSONDecodeError:
                                    continue
            else:
                # OpenAI兼容API（DeepSeek/Qwen/OpenAI等）
                url = f"{base_url}/v1/chat/completions"
                headers = {
                    "Authorization": f"Bearer {model.api_key}",
                    "Content-Type": "application/json",
                }
                payload = {
                    "model": model.model_id,
                    "messages": messages,
                    "temperature": 0.7,
                    "max_tokens": model.max_tokens,
                    "stream": True,
                }
                if model.extra_config:
                    try:
                        extra = json.loads(model.extra_config)
                        if isinstance(extra, dict):
                            payload.update(extra)
                    except json.JSONDecodeError:
                        pass

                async with httpx.AsyncClient(timeout=120.0) as client:
                    async with client.stream("POST", url, headers=headers, json=payload) as resp:
                        async for line in resp.aiter_lines():
                            if line.startswith("data: "):
                                data_str = line[6:]
                                if data_str.strip() == "[DONE]":
                                    yield f"data: {json.dumps({'done': True}, ensure_ascii=False)}\n\n"
                                    break
                                try:
                                    data = json.loads(data_str)
                                    delta = data.get("choices", [{}])[0].get("delta", {})
                                    content = delta.get("content", "")
                                    if content:
                                        yield f"data: {json.dumps({'content': content}, ensure_ascii=False)}\n\n"
                                except json.JSONDecodeError:
                                    continue

            # 更新调用次数
            DigitalEmployeeDao.update(db, employee.id, calls=employee.calls + 1)

        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)[:200]}, ensure_ascii=False)}\n\n"

    return StreamingResponse(
        stream_response(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        }
    )
