import httpx
import time
from core.database import SessionLocal
from dao.ai_model_dao import AiModelDao

db = SessionLocal()
m = AiModelDao.get_by_id(db, 2)
db.close()

base = m.base_url.rstrip("/")
url = f"{base}/v1/chat/completions"
headers = {"Authorization": f"Bearer {m.api_key}", "Content-Type": "application/json"}

# 测试1: 使用数据库中的 model_id
print(f"=== Test 1: model_id = {m.model_id} ===")
payload = {
    "model": m.model_id,
    "messages": [{"role": "user", "content": "你好"}],
    "max_tokens": 100,
    "stream": False,
}
start = time.time()
try:
    with httpx.Client(timeout=60.0) as client:
        resp = client.post(url, headers=headers, json=payload)
        elapsed = time.time() - start
        print(f"Status: {resp.status_code}, Time: {elapsed:.2f}s")
        print(f"Response: {resp.text[:300]}")
except Exception as e:
    elapsed = time.time() - start
    print(f"Error after {elapsed:.2f}s: {type(e).__name__}: {e}")

# 测试2: 使用 deepseek-chat
print(f"\n=== Test 2: model_id = deepseek-chat ===")
payload2 = {
    "model": "deepseek-chat",
    "messages": [{"role": "user", "content": "你好"}],
    "max_tokens": 100,
    "stream": False,
}
start = time.time()
try:
    with httpx.Client(timeout=60.0) as client:
        resp = client.post(url, headers=headers, json=payload2)
        elapsed = time.time() - start
        print(f"Status: {resp.status_code}, Time: {elapsed:.2f}s")
        print(f"Response: {resp.text[:300]}")
except Exception as e:
    elapsed = time.time() - start
    print(f"Error after {elapsed:.2f}s: {type(e).__name__}: {e}")
