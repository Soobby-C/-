import re
from typing import Tuple


# 敏感词库（示例）
SENSITIVE_WORDS = [
    "暴力", "色情", "赌博", "毒品", "诈骗", "恐怖", "邪教",
    "反动", "分裂", "煽动", "造谣", "诽谤", "侮辱", "谩骂",
    "枪支", "爆炸", "走私", "洗钱", "传销", "非法集会"
]

# 高风险关键词
HIGH_RISK_WORDS = [
    "恐怖袭击", "爆炸物", "毒品交易", "人口贩卖", "儿童色情",
    "恐怖主义", "极端主义", "分裂国家"
]


def ai_content_review(content: str) -> Tuple[str, str, str]:
    """
    AI内容审核（基于规则+关键词）
    返回: (status, risk_level, risk_reason)
    - status: normal / pending_review / blocked
    - risk_level: low / medium / high
    """
    if not content or not content.strip():
        return "normal", "low", ""

    # 1. 检查高风险词 -> 直接屏蔽
    for word in HIGH_RISK_WORDS:
        if word in content:
            return "blocked", "high", f"包含高风险敏感词: {word}"

    # 2. 检查敏感词 -> 待审核
    matched_sensitive = []
    for word in SENSITIVE_WORDS:
        if word in content:
            matched_sensitive.append(word)

    if matched_sensitive:
        return "pending_review", "medium", f"包含敏感词: {', '.join(matched_sensitive)}"

    # 3. 检查特殊模式（如大量重复字符、特殊符号等）
    if re.search(r'(.)\1{10,}', content):
        return "pending_review", "low", "包含异常重复字符"

    # 4. 正常内容
    return "normal", "low", ""


def get_blocked_content_preview(content: str, max_len: int = 50) -> str:
    """获取被屏蔽内容的预览（用于后台审核）"""
    if len(content) > max_len:
        return content[:max_len] + "..."
    return content
