import asyncio
from ensurepip import __main__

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


class MainWorkflow(Workflow):
    @step
    async def start(
        self, ctx: Context, ev: StartEvent, reflection_workflow: Workflow
    ) -> Step2Event:
        print("Need to run reflection")
        print(ev.query, "在MainWorkflow.start")
        res = await reflection_workflow.run(query=ev.query)

        return Step2Event(query=res)

    @step
    async def step_two(self, ctx: Context, ev: Step2Event) -> StopEvent:
        print("Query is ", ev.query)
        print(ev.result, "在MainWorkflow.step_two")
        # do something with the query here
        return StopEvent(result=ev.query)

class ReflectionFlow(Workflow):
    @step
    async def sub_start(self, ctx: Context, ev: StartEvent) -> StopEvent:
        print("Doing custom reflection")
        print(ev.query, "在ReflectionFlow.start")
        return StopEvent(result="很好!")

async def main():
    w = MainWorkflow(timeout=10, verbose=False)
    w.add_workflows(reflection_workflow=ReflectionFlow())
    result = await w.run(query="你好吗！")
    print(result)

if __name__ == "__main__":
    asyncio.run(main())