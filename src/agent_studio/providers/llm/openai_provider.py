from langchain_core.language_models.chat_models import BaseChatModel
from langchain_openai import ChatOpenAI
from agent_studio.interfaces.base_llm import LLMProviderInterface
from agent_studio.core.config import settings, load_yaml_config


class OpenAIProvider(LLMProviderInterface):
    def get_model(self, model_id: str, temperature: float = 0.0) -> BaseChatModel:
        api_key = settings.get_env_var("OPENAI_API_KEY", "mock-key")

        # Resolve dynamic base_url from models.yaml
        models_cfg = load_yaml_config(settings.get_config_path("models.yaml"))
        openai_cfg = models_cfg.get("providers", {}).get("openai", {})
        base_url = openai_cfg.get("base_url")

        return ChatOpenAI(
            model=model_id,
            api_key=api_key,
            temperature=temperature,
            streaming=True,
            base_url=base_url,
        )
