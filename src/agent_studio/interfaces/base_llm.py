from abc import ABC, abstractmethod
from langchain_core.language_models.chat_models import BaseChatModel


class LLMProviderInterface(ABC):
    @abstractmethod
    def get_model(self, model_id: str, temperature: float = 0.0) -> BaseChatModel:
        """Instantiate and return a bound LangChain LLM instance."""
        pass
