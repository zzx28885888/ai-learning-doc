"""同一笔预算，先调用工具，再纠正一次错误输出。"""
import os
from typing import Literal

os.environ['PYDANTIC_AI_NO_VERSION_CHECK'] = '1'
os.environ['PYDANTIC_AI_NO_BANNER'] = '1'

from pydantic import BaseModel, PositiveInt
from pydantic_ai import Agent, ModelRetry, RunContext
from pydantic_ai.messages import ModelResponse, ToolCallPart
from pydantic_ai.models.function import FunctionModel

from agent import calculate


class Budget(BaseModel):
    amount: PositiveInt
    currency: Literal["CNY"]


def exercise():
    events = []

    def scripted(messages, info):
        if not events:
            events.append("计算")
            part = ToolCallPart("total", {})
        else:
            wrong = len(events) == 1
            events.append("误报" if wrong else "更正")
            part = ToolCallPart(info.output_tools[0].name,
                                {"amount": 1500 if wrong else 1440, "currency": "CNY"})
        return ModelResponse(parts=[part])

    agent = Agent(FunctionModel(scripted), output_type=Budget, deps_type=dict)

    @agent.tool
    def total(ctx: RunContext[dict]) -> int:
        """计算三人四天每天每人 120 元的总预算。"""
        ctx.deps["sum"] = calculate("120*3*4")["result"]
        return ctx.deps["sum"]

    @agent.output_validator
    def reconcile(ctx: RunContext[dict], value: Budget) -> Budget:
        if value.amount != ctx.deps.get("sum"):
            raise ModelRetry("请按工具回执更正金额")
        return value

    result = agent.run_sync("请核算预算。", deps={}).output
    assert events == ["计算", "误报", "更正"] and result.amount == 1440
    print(" → ".join(events), result.model_dump_json())


if __name__ == "__main__":
    exercise()
