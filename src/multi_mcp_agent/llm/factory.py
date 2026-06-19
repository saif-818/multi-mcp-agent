from functools import lru_cache

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_google_genai import ChatGoogleGenerativeAI

from multi_mcp_agent.config.settings import get_settings


def _build_gemini_model(model_name: str) -> BaseChatModel:
    settings = get_settings()
    return ChatGoogleGenerativeAI(
        model=model_name,
        google_api_key=settings.gemini_api_key,
        temperature=1.0,
        max_tokens=None,
        timeout=None,
        max_retries=2,
    )


def get_chat_model(
    model_name: str | None = None,
) -> BaseChatModel:
    settings = get_settings()
    model_name = model_name or settings.default_model
    return _build_gemini_model(model_name=model_name)


@lru_cache(maxsize=1)
def get_default_model() -> BaseChatModel:
    settings = get_settings()
    return _build_gemini_model(settings.default_model)
