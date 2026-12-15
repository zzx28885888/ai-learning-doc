"""只做路由，不执行付款或写入。"""
import os
from typing import TypedDict

os.environ['LANGSMITH_TRACING'] = 'false'
os.environ['LANGCHAIN_TRACING_V2'] = 'false'

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    amount: int
    limit: int
    status: str


def route(state: State):
    return "通过" if 0 < state["amount"] <= state["limit"] else "复核"


graph = StateGraph(State)
graph.add_node("通过", lambda s: {"status": "预算内"})
graph.add_node("复核", lambda s: {"status": "请人工核对"})
graph.add_conditional_edges(START, route, ["通过", "复核"])
for name in ["通过", "复核"]:
    graph.add_edge(name, END)
app = graph.compile()

if __name__ == "__main__":
    for amount, expected in [(1440, "预算内"), (1441, "请人工核对"), (0, "请人工核对")]:
        result = app.invoke({"amount": amount, "limit": 1440, "status": "待审"})
        assert result["status"] == expected
        print(amount, expected)
