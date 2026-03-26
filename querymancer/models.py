from langchain_core.language_models.chat_models import BaseChatModel
from langchain_groq import ChatGroq

from querymancer.config import Config, ModelConfig, ModelProvider


def create_llm(model_config: ModelConfig) -> BaseChatModel:
    """
    Create and return a chat LLM based on the provider.
    """

    if model_config.provider == ModelProvider.GROQ:

        if not Config.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is not set. Please add it to your environment variables.")

        return ChatGroq(
            model=model_config.name,
            temperature=model_config.temperature,
            api_key=Config.GROQ_API_KEY,
        )

    raise ValueError(f"Unsupported model provider: {model_config.provider}")