from abc import ABC, abstractmethod
from typing import Any


class BaseProcessor(ABC):
    @abstractmethod
    async def process(self, *args: Any, **kwargs: Any) -> Any:
        pass
