"""tokenhub 中转服务的自定义 Embedding 适配器。

llama_index 自带的 OpenAIEmbedding 对 model 名有白名单校验，
无法使用 tokenhub 的 kinfra-text-embedding-* 模型，这里直接走 OpenAI SDK。
"""

import os
from typing import List

from llama_index.core.embeddings import BaseEmbedding
from openai import OpenAI


class TokenHubEmbedding(BaseEmbedding):
    """通过 tokenhub (OpenAI 兼容接口) 调用文本嵌入模型。"""

    model_name: str = "kinfra-text-embedding-0.6b"

    def _client(self) -> OpenAI:
        return OpenAI(
            api_key=os.environ.get("OPENAI_API_KEY"),
            base_url=os.environ.get("OPENAI_BASE_URL"),
        )

    def _embed(self, texts: List[str]) -> List[List[float]]:
        resp = self._client().embeddings.create(
            input=texts,
            model=self.model_name,
            encoding_format="float",  # tokenhub 只支持 float，默认 base64 会报 400
        )
        return [item.embedding for item in resp.data]

    def _get_text_embedding(self, text: str) -> List[float]:
        return self._embed([text])[0]

    def _get_text_embeddings(self, texts: List[str]) -> List[List[float]]:
        return self._embed(texts)

    def _get_query_embedding(self, query: str) -> List[float]:
        return self._embed([query])[0]

    async def _aget_query_embedding(self, query: str) -> List[float]:
        return self._get_query_embedding(query)

    async def _aget_text_embedding(self, text: str) -> List[float]:
        return self._get_text_embedding(text)

    async def _aget_text_embeddings(self, texts: List[str]) -> List[List[float]]:
        return self._get_text_embeddings(texts)
