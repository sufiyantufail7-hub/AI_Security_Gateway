from abc import ABC, abstractmethod

class AIPlatform(ABC):
    @abstractmethod
    def chat(self,prompt : str) -> str:
        """Prompt to AI and response text"""
        pass
