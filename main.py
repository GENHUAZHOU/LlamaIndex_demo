import os

from llama_index.core import VectorStoreIndex, SimpleDirectoryReader
from llama_index.core import Settings
from tokenhub_embed import TokenHubEmbedding
from DeepSeekOpenAI import llm

# 嵌入模型走 tokenhub 中转，否则默认 OpenAIEmbedding 会直连 api.openai.com 导致 401
Settings.embed_model = TokenHubEmbedding()

documents = SimpleDirectoryReader("data").load_data()
index = VectorStoreIndex.from_documents(documents)
query_engine = index.as_query_engine(llm=llm)
response = query_engine.query("有哪些文件，分类列出清单。")
print(response)