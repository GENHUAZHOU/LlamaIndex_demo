import asyncio

from llama_index.core.workflow import (
    StartEvent,
    StopEvent,
    Workflow,
    step,
    Event,
    Context,
)

class Step2Event(Event):
    query: str
    result: str = ""

class DefaultSubflow(Workflow):
    @step()
    async def sub_start(self, ctx: Context, ev: StartEvent) -> StopEvent:
        print("Doing basic reflection")
        print("默认工作流")
        return StopEvent(result="Improved query")

class ReflectionFlow(Workflow):
    @step
    async def sub_start(self, ctx: Context, ev: StartEvent) -> StopEvent:
        print("Doing custom reflection")
        print(ev.query, "在ReflectionFlow.start")
        return StopEvent(result="很好!")

class MainWorkflow(Workflow):
    def __init__(self, timeout=10, verbose=False):
        super().__init__(timeout, verbose)
        self.reflectionFlow = DefaultSubflow()

    @step
    async def start(
        self, ctx: Context, ev: StartEvent
    ) -> Step2Event:
        print("Need to run reflection")
        print(ev.query, "在MainWorkflow.start")
        res = await self.reflectionFlow.run(query=ev.query)
        return Step2Event(query=res, result=res)

    @step
    async def step_two(self, ctx: Context, ev: Step2Event) -> StopEvent:
        print("Query is ", ev.query)
        print(ev.result, "在MainWorkflow.step_two")
        # do something with the query here
        return StopEvent(result=ev.query)

    def add_workflows(self, w: Workflow):
        self.reflectionFlow = w



async def main():
    w = MainWorkflow(timeout=10, verbose=False)
    w.add_workflows(ReflectionFlow())
    result = await w.run(query="你好吗！")
    print(result)

if __name__ == "__main__":
    asyncio.run(main())