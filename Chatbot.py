import os
from typing import Dict, List

import nest_asyncio

from llama_index.core import StorageContext
from tokenhub_embed import TokenHubEmbedding

from llama_index.core import load_index_from_storage

from llama_index.core.tools import QueryEngineTool, ToolMetadata

from llama_index.llms.openai import OpenAI
from llama_index.core.base.llms.types import LLMMetadata, MessageRole
from llama_index.core.query_engine import SubQuestionQueryEngine

nest_asyncio.apply()

nest_asyncio.apply()

years = [2022, 2021, 2020, 2019]

doc_set = {}
all_docs = []

# 文件解析
def parse_doc():
    from llama_index.readers.file import UnstructuredReader
    from pathlib import Path

    loader = UnstructuredReader()
    for year in years:
        year_docs = loader.load_data(
            file=Path(f"./UBER/UBER_{year}.html"), split_documents=False
        )
        # insert year metadata into each year
        for d in year_docs:
            d.metadata = {"year": year}
        doc_set[year] = year_docs
        all_docs.extend(year_docs)

# 设置向量索引：嵌入模型走 tokenhub 中转（默认 OpenAIEmbedding 会直连 api.openai.com 导致 401）
def embed_doc()->Dict:
    '''

    :return:
    '''
    from llama_index.core import VectorStoreIndex, StorageContext
    from llama_index.core import Settings

    Settings.chunk_size = 512
    Settings.embed_model = TokenHubEmbedding()
    index_set = {}
    for year in years:
        storage_context = StorageContext.from_defaults()
        cur_index = VectorStoreIndex.from_documents(
            doc_set[year],
            storage_context=storage_context,
        )
        index_set[year] = cur_index
        storage_context.persist(persist_dir=f"./storage/{year}")

    return index_set


# 磁盘加载索引
def load_doc()-> Dict:
    index_set = {}
    for year in years:
        storage_context = StorageContext.from_defaults(
            persist_dir=f"./storage/{year}"
        )
        cur_index = load_index_from_storage(
            storage_context,
        )
        index_set[year] = cur_index
    return index_set

tools = []

# 查询引擎
def build_index_set()->List:
    index_set = load_doc()
    individual_query_engine_tools = [
        QueryEngineTool(
            query_engine=index_set[year].as_query_engine(),
            metadata=ToolMetadata(
                name=f"vector_index_{year}",
                description=f"useful for when you want to answer queries about the {year} SEC 10-K for Uber",
            ),
        )
        for year in years
    ]
    tools = individual_query_engine_tools
    return individual_query_engine_tools


# 模型查询：统一使用 llama_index 的 LLM，不再混用 langchain 的 ChatOpenAI
# DeepSeek 走 OpenAI 兼容接口，但模型名不在 llama_index 内置的 OpenAI 映射表里，
# 访问 llm.metadata 会因 openai_modelname_to_contextsize() 查表失败而抛 ValueError。
# 故自定义子类重写 metadata，绕过对 OpenAI 官方模型名的校验。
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

query_engine = SubQuestionQueryEngine.from_defaults(
    query_engine_tools=build_index_set(),
    llm=llm,
)

# 机器人查询代理
query_engine_tool = QueryEngineTool(
    query_engine=query_engine,
    metadata=ToolMetadata(
        name="sub_question_query_engine",
        description="useful for when you want to answer queries that require analyzing multiple SEC 10-K documents for Uber",
    ),
)

tools = tools + [query_engine_tool]


from llama_index.agent.openai import OpenAIAgent
agent = OpenAIAgent.from_tools(tools, llm=llm, verbose=True)

response = agent.chat(
    "What were some of the biggest risk factors in 2020 for Uber?"
)
print(str(response))