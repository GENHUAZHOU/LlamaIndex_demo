import os

from llama_index.core.base.llms.types import LLMMetadata, MessageRole
from llama_index.llms.openai import OpenAI
from llama_index.llms.deepseek import DeepSeek

class DeepSeekOpenAI(OpenAI):
    @property
    def metadata(self) -> LLMMetadata:
        return LLMMetadata(
            context_window=128000,
            num_output=8192,
            is_chat_model=True,
            is_function_calling_model=True,
            model_name=self.model,
            system_role=MessageRole.SYSTEM,
        )

llm = DeepSeekOpenAI(
    model=os.environ.get("OPENAI_MODEL"),
    api_base=os.environ.get("OPENAI_BASE_URL"),   # ← URL 在这里
    api_key=os.environ.get("OPENAI_API_KEY"),
)



DeepSeekLLM = DeepSeek(
    model=os.getenv("OPENAI_MODEL"),
    api_base=os.getenv("OPENAI_BASE_URL"),
    api_key=os.getenv("OPENAI_API_KEY"),
)