import json
import ollama
import hashlib
from uuid import UUID

from app.core.config import settings
from app.schemas.expense import AIInsight
from app.db.redis import redis_client

AI_CACHE_TTL_SECONDS = 1800  # 30 minutes

class AIService:
    @staticmethod
    def _build_cache_key(user_id: UUID | str, summary_data: dict) -> str:
        payload_str = json.dumps(summary_data, sort_keys=True, default=str)
        data_hash = hashlib.sha256(payload_str.encode("utf-8")).hexdigest()[:16]
        return f"ai_insight:{user_id}:{data_hash}"



    @staticmethod
    async def generate_insight(user_id: UUID | str, summary_data: dict) -> AIInsight | None:
        if not summary_data.get("by_category"):
            return AIInsight(
                summary="No expense data available to analyze yet.",
                tips=["Start logging your daily expenses to recieve personalized savings tips."]
            )

        cache_key = AIService._build_cache_key(user_id, summary_data)
        # Check Redis cache first (fail-open if Redis is unreachable)
        try:
            cached_data = await redis_client.get(cache_key)
            if cached_data:
                return AIInsight.model_validate_json(cached_data)
        except Exception:
            pass

        # Cache miss -> call local Ollama
        client = ollama.AsyncClient(
            host=getattr(settings, "OLLAMA_HOST", "http://localhost:11434")
        )

        prompt = f"""
            Analyze this user's monthly finances:
            - Total Spending: ${summary_data.get('total_spending')}
            - Current Month Spending: ${summary_data.get('current_month_spending')}
            - Category Breakdown: {summary_data.get('by_category')}

            Provide:
            1. A 2-sentence summary highlighting the top spending area.
            2. Exactly 3 realistic, actionable tips to reduce expenses.
            Respond ONLY with a valid JSON object in this format:
            {{
                "summary": "...",
                "tips": ["tip 1", "tip 2", "tip 3"]
            }}
            """

        try:
            response = await client.chat(
                model=getattr(settings, "OLLAMA_MODEL", "qwen2.5:3b"),
                messages=[
                    {"role": "system", "content": "You are a professional financial advisor. Always respond in valid JSON format."},
                    {"role": "user", "content": prompt}
                ],
                format="json",
                options={
                    "temperature": 0.3,
                    "num_ctx": 2048,
                    "top_p": 0.9
                }
            )
            result_json = json.loads(response.message.content)
            insight = AIInsight(**result_json)

            try:
                await redis_client.setex(
                    cache_key,
                    AI_CACHE_TTL_SECONDS,
                    insight.model_dump_json()
                )
            except Exception:
                pass

            return insight



        except Exception as e:
            return AIInsight(
                summary="AI service is currently unavailable.",
                tips=["Ensure your local ollama server is running."]
            )