import asyncio

from llama_index.core.workflow import (
    StartEvent,
    StopEvent,
    Workflow,
    step,
    Event,
    Context,
)

class TestWorkflow(Workflow):
    pass

@step(workflow=TestWorkflow)
def some_step(ev: StartEvent) -> StopEvent:
    print("从无绑定函数创建工作流")
    return StopEvent()

async def main():
    w = TestWorkflow(timeout=10, verbose=True)
    result = await w.run()
    print(result)

if __name__ == "__main__":
    asyncio.run(main())