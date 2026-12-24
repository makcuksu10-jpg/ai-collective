"""
OZON AI Team — LLM Pool (Управление LLM моделями)
Поддержка: Google Gemini, OpenAI, локальные модели
"""
import asyncio
from typing import Optional
from dataclasses import dataclass
from app.config import settings
from app.core.logger import get_logger

logger = get_logger("tools.llm_pool")
GEMINI_MODEL = "gemini-1.5-flash"


@dataclass
class LLMResponse:
    """Ответ от LLM"""
    text: str
    model: str
    tokens_used: int = 0
    latency_ms: int = 0


class LLMPool:
    """
    Пул LLM моделей — управляет доступом к разным моделям,
    балансирует нагрузку, кэширует результаты
    """

    def __init__(self):
        self._gemini_model = None
        self._current_model: Optional[str] = None
        self._cache: dict[str, LLMResponse] = {}
        self._max_cache_size = 1000
        self._rate_limits: dict[str, float] = {}  # model -> last_request_time
        self._min_interval = 0.5  # Минимальный интервал между запросами (сек)

    async def _get_gemini_model(self, model_name: str = "gemini-pro"):
        """Получить модель Gemini"""
        # Маппинг коротких имен на полные
        model_mapping = {
            "gemini-pro": "gemini-1.5-pro",
            "gemini-flash": "gemini-1.5-flash",
            "gemini-1.5-pro": "gemini-1.5-pro",
            "gemini-1.5-flash": "gemini-1.5-flash",
        }
        
        full_model_name = model_mapping.get(model_name, model_name)
        
        if self._gemini_model is None or self._current_model != full_model_name:
            try:
                import google.generativeai as genai
                genai.configure(api_key=settings.gemini_api_key)
                self._gemini_model = genai.GenerativeModel(full_model_name)
                self._current_model = full_model_name
                logger.info(f"Gemini model '{full_model_name}' initialized")
            except ImportError:
                logger.error("google-generativeai not installed")
                raise
            except Exception as e:
                logger.error(f"Failed to initialize Gemini: {e}")
                raise
        return self._gemini_model

    async def generate(
        self,
        prompt: str,
        model: str = "gemini-1.5-pro",
        temperature: float = 0.7,
        max_tokens: int = 2048,
        system_prompt: str = None,
        use_cache: bool = True,
    ) -> LLMResponse:
        # Маппинг коротких имен на полные
        model_mapping = {
            "gemini-pro": "gemini-1.5-pro",
            "gemini-flash": "gemini-1.5-flash",
            "gemini-1.5-pro": "gemini-1.5-pro",
            "gemini-1.5-flash": "gemini-1.5-flash",
        }
        model = model_mapping.get(model, model)
        """
        Генерация текста через LLM

        Args:
            prompt: Текст запроса
            model: Название модели (gemini-pro, gemini-flash)
            temperature: Температура генерации (0.0 - 1.0)
            max_tokens: Максимальное количество токенов
            system_prompt: Системный промпт
            use_cache: Использовать кэширование
        """
        import time
        start_time = time.time()

        # Check cache
        cache_key = f"{model}:{system_prompt}:{prompt}:{temperature}"
        if use_cache and cache_key in self._cache:
            logger.debug(f"Cache hit for: {prompt[:50]}...")
            return self._cache[cache_key]

        # Rate limiting
        if model in self._rate_limits:
            elapsed = time.time() - self._rate_limits[model]
            if elapsed < self._min_interval:
                await asyncio.sleep(self._min_interval - elapsed)

        self._rate_limits[model] = time.time()

        try:
            if model.startswith("gemini"):
                response = await self._generate_gemini(
                    prompt, model, temperature, max_tokens, system_prompt
                )
            else:
                raise ValueError(f"Unsupported model: {model}")

            latency = int((time.time() - start_time) * 1000)

            result = LLMResponse(
                text=response,
                model=model,
                tokens_used=0,  # TODO: Parse from API response
                latency_ms=latency,
            )

            # Cache result
            if use_cache:
                self._cache[cache_key] = result
                if len(self._cache) > self._max_cache_size:
                    # Remove oldest entries
                    oldest_keys = list(self._cache.keys())[:100]
                    for key in oldest_keys:
                        del self._cache[key]

            return result

        except Exception as e:
            logger.error(f"LLM generation error: {e}")
            raise

    async def _generate_gemini(
        self,
        prompt: str,
        model_name: str,
        temperature: float,
        max_tokens: int,
        system_prompt: Optional[str],
    ) -> str:
        """Генерация через Google Gemini"""
        import httpx

        full_prompt = f"{system_prompt}\n\n{prompt}" if system_prompt else prompt
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent"
        body = {
            "contents": [{"parts": [{"text": full_prompt}]}],
            "generationConfig": {"maxOutputTokens": max(max_tokens, 8192)},
        }
        async with httpx.AsyncClient(timeout=120) as client:
            r = await client.post(url, json=body, headers={"x-goog-api-key": settings.gemini_api_key})
        if r.status_code != 200:
            raise RuntimeError(f"Gemini {r.status_code}: {r.text[:300]}")
        data = r.json()
        candidates = data.get("candidates", [])
        if not candidates:
            raise RuntimeError(f"Gemini вернул пустой список кандидатов: {data}")
        parts = candidates[0]["content"]["parts"]
        return "".join(p.get("text", "") for p in parts)

    async def generate_seo_description(
        self,
        product_name: str,
        category: str,
        keywords: list[str],
        competitors_descriptions: list[str] = None,
    ) -> str:
        """Специализированная генерация SEO-описания"""
        prompt = f"""Создай SEO-оптимизированное описание товара для маркетплейса OZON.

Товар: {product_name}
Категория: {category}
Ключевые слова: {', '.join(keywords)}

Требования:
- Длина: 500-1000 символов
- Используй ключевые слова естественно
- Пиши привлекательно для покупателя
- Укажи преимущества и характеристики
- Не используй HTML-теги
"""
        if competitors_descriptions:
            prompt += f"\nПримеры описаний конкурентов (для анализа):\n"
            for i, desc in enumerate(competitors_descriptions[:3], 1):
                prompt += f"{i}. {desc[:200]}...\n"

        response = await self.generate(
            prompt=prompt,
            model="gemini-pro",
            temperature=0.7,
            system_prompt="Ты — эксперт по SEO-копирайтингу для маркетплейсов. Создавай описания, которые продают.",
        )
        return response.text

    async def generate_product_title(
        self,
        product_name: str,
        category: str,
        keywords: list[str],
        max_length: int = 150,
    ) -> str:
        """Генерация SEO-заголовка"""
        prompt = f"""Создай SEO-оптимизированный заголовок для товара на OZON.

Товар: {product_name}
Категория: {category}
Ключевые слова: {', '.join(keywords)}

Требования:
- Максимальная длина: {max_length} символов
- Включи основные ключевые слова
- Пиши понятно и привлекательно
- Не используй спецсимволы и CAPS LOCK

Верни ТОЛЬКО заголовок, без пояснений."""

        response = await self.generate(
            prompt=prompt,
            model="gemini-flash",
            temperature=0.5,
        )
        return response.text.strip()

    async def analyze_competitor(
        self,
        competitor_data: dict,
        our_product: dict,
    ) -> dict:
        """Анализ карточки конкурента"""
        prompt = f"""Проанализируй карточку конкурента и предложи улучшения для нашей карточки.

Карточка конкурента:
- Название: {competitor_data.get('title', 'N/A')}
- Цена: {competitor_data.get('price', 'N/A')}
- Рейтинг: {competitor_data.get('rating', 'N/A')}
- Отзывы: {competitor_data.get('reviews_count', 'N/A')}
- Описание: {competitor_data.get('description', 'N/A')[:500]}

Наш товар:
- Название: {our_product.get('title', 'N/A')}
- Цена: {our_product.get('price', 'N/A')}
- Рейтинг: {our_product.get('rating', 'N/A')}

Ответь в формате JSON:
{{
  "strengths": ["сильные стороны конкурента"],
  "weaknesses": ["слабые стороны конкурента"],
  "recommendations": ["рекомендации для нашей карточки"],
  "price_analysis": "анализ ценообразования"
}}"""

        response = await self.generate(
            prompt=prompt,
            model="gemini-pro",
            temperature=0.3,
            system_prompt="Ты — аналитик маркетплейсов. Отвечай строго в формате JSON.",
        )

        import json
        try:
            return json.loads(response.text)
        except json.JSONDecodeError:
            return {"raw_response": response.text}

    async def answer_customer_question(
        self,
        question: str,
        product_info: dict,
    ) -> str:
        """Генерация ответа на вопрос покупателя"""
        prompt = f"""Ответь на вопрос покупателя о товаре вежливо и профессионально.

Товар: {product_info.get('title', 'N/A')}
Описание: {product_info.get('description', 'N/A')[:500]}
Характеристики: {product_info.get('attributes', 'N/A')}

Вопрос покупателя: {question}

Требования к ответу:
- Будь вежлив и профессионален
- Дай полный и полезный ответ
- Не выдумывай информацию, которой нет в описании
- Длина: 100-300 символов
- Не используй обращения "Здравствуйте" и подписи"""

        response = await self.generate(
            prompt=prompt,
            model="gemini-flash",
            temperature=0.6,
            system_prompt="Ты — служба поддержки магазина на OZON. Отвечай на вопросы покупателей.",
        )
        return response.text.strip()

    def clear_cache(self):
        """Очистить кэш"""
        self._cache.clear()
        logger.info("LLM cache cleared")


# Singleton
llm_pool = LLMPool()
