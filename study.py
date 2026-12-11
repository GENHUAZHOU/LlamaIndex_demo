from llama_index.llms.openai import OpenAI
import os

llm = OpenAI(
    model=os.getenv("OPENAI_MODEL"),
    api_base=os.getenv("OPENAI_API_URL"),
    api_key=os.getenv("OPENAI_API_KEY"))

response = llm.complete("William Shakespeare is ")
print(response)