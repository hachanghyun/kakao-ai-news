"""OpenAI 호출 공통 함수. 키가 없거나 실패하면 None을 돌려주고, 호출한 쪽이 AI 없이 처리합니다."""
import json
import os

from dotenv import load_dotenv

load_dotenv()
OPENAI_KEY = os.getenv("OPENAI_API_KEY")
AI_MODEL = os.getenv("AI_MODEL") or "gpt-5-nano"   # 안 되면 OpenAI 대시보드에 보이는 저렴한 모델명으로 교체


def ask_json(system: str, user: str):
    """AI에게 JSON으로 답하게 하고 파싱해서 돌려줌. 실패하면 None."""
    if not OPENAI_KEY:
        print("ℹ️ OPENAI_API_KEY 없음 → AI 없이 진행 (.env 확인)")
        return None
    try:
        from openai import OpenAI
        client = OpenAI(api_key=OPENAI_KEY)
        res = client.chat.completions.create(
            model=AI_MODEL,
            messages=[{"role": "system", "content": system},
                      {"role": "user", "content": user}],
        )
        raw = (res.choices[0].message.content or "").strip()
        start = min([i for i in (raw.find("["), raw.find("{")) if i != -1], default=-1)
        if start == -1:
            raise ValueError("JSON 없음")
        end = max(raw.rfind("]"), raw.rfind("}")) + 1
        return json.loads(raw[start:end])
    except Exception as e:  # noqa: BLE001
        print(f"⚠️ AI 호출 실패, AI 없이 진행합니다: {e}")
        return None
