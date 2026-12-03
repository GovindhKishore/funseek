from abc import ABC, abstractmethod

class BaseProvider(ABC):
    @abstractmethod
    def generate(self, prompt: str) -> str | None:
        """Return the model's text response, or None if the request fails."""
        pass