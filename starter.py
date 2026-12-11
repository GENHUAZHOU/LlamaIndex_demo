import asyncio
from pathlib import Path

import nest_asyncio
from llama_index.core.agent.workflow import FunctionAgent
from DeepSeekOpenAI import llm

from llama_index.core.workflow import Context

nest_asyncio.apply()

# 向量文档查询
query_engine = None
dir = "./storage/paul_graham_essay"

if Path(dir).is_dir():
    from llama_index.core import StorageContext, load_index_from_storage

    storage_context = StorageContext.from_defaults(persist_dir=dir)
    index = load_index_from_storage(storage_context)
    query_engine = index.as_query_engine(llm=llm)
else:
    from llama_index.core import SimpleDirectoryReader, VectorStoreIndex, Settings
    from tokenhub_embed import TokenHubEmbedding

    # 嵌入模型走 tokenhub 中转，否则默认 OpenAIEmbedding 会直连 api.openai.com 导致 401
    Settings.embed_model = TokenHubEmbedding()
    # Create a RAG tool using LlamaIndex
    documents = SimpleDirectoryReader("data").load_data()
    index = VectorStoreIndex.from_documents(documents)
    # 必须显式传入 llm，否则默认 OpenAI LLM 会直连 api.openai.com 导致 401
    query_engine = index.as_query_engine(llm=llm)
    # Save the index
    index.storage_context.persist(dir)


# Define a simple calculator tool
def multiply(a: float, b: float) -> float:
    """Useful for multiplying two numbers."""
    return a * b

async def search_documents(query: str) -> str:
    """Useful for answering natural language questions about an personal essay written by Paul Graham."""
    response = await query_engine.aquery(query)
    return str(response)

# Create an enhanced workflow with both tools
agent = FunctionAgent(
    tools=[multiply, search_documents],
    llm=llm,
    system_prompt="""You are a helpful assistant that can perform calculations and search through documents to answer questions.""",
)

# create context
ctx = Context(agent)

# Now we can ask questions about the documents or do calculations
async def main():
    response = await agent.run(
        "What did the author do in college? Also, what's 7 * 8?", ctx = ctx
    )
    print(response)

    response = await agent.run(
        "刚才算术结果是多少?", ctx=ctx
    )
    print(response)


# Run the agent
if __name__ == "__main__":
    asyncio.run(main())