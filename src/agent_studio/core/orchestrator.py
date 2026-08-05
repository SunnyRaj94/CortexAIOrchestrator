import asyncio
from typing import Dict, Any
from langgraph.graph import StateGraph, END
from agent_studio.models.graph_state import GraphState, NodeResult
from agent_studio.core.slash_router import (
    is_slash_command,
    parse_slash_command,
    execute_slash_command,
)


async def router_node(state: GraphState) -> GraphState:
    text = state["user_input"]
    if is_slash_command(text):
        cmd, args = parse_slash_command(text)
        res = execute_slash_command(cmd, args)
        state["is_slash_command"] = True
        state["command_name"] = cmd
        state["command_args"] = args
        state["node_outputs"][f"slash_{cmd}"] = res
        if res["status"] == "error":
            state["merged_response"] = f"❌ {res['error_message']}"
        else:
            state["merged_response"] = str(res["data"]["result"])
    else:
        state["is_slash_command"] = False
    return state


async def planner_node(state: GraphState) -> GraphState:
    if state["is_slash_command"]:
        return state
    state["plan"] = [
        {
            "step_id": "1",
            "target_node": "web_search",
            "payload": {"query": state["user_input"]},
            "dependencies": [],
        }
    ]
    return state


async def execution_node(state: GraphState) -> GraphState:
    if state["is_slash_command"]:
        return state
    state["node_outputs"]["web_search"] = {
        "node_id": "web_search",
        "status": "success",
        "data": "Search results for query",
        "error_message": None,
    }
    return state


async def merge_node(state: GraphState) -> GraphState:
    if state["is_slash_command"]:
        return state
    outputs = [
        f"{k}: {v['data']}"
        for k, v in state["node_outputs"].items()
        if v["status"] == "success"
    ]
    state["merged_response"] = "\n".join(outputs)
    return state


def should_skip_planning(state: GraphState) -> str:
    return "end" if state["is_slash_command"] else "planner"


def build_global_agent_graph():
    builder = StateGraph(GraphState)
    builder.add_node("router", router_node)
    builder.add_node("planner", planner_node)
    builder.add_node("execution", execution_node)
    builder.add_node("merge", merge_node)

    builder.set_entry_point("router")
    builder.add_conditional_edges(
        "router", should_skip_planning, {"end": END, "planner": "planner"}
    )
    builder.add_edge("planner", "execution")
    builder.add_edge("execution", "merge")
    builder.add_edge("merge", END)

    return builder.compile()


async def run_orchestrator(user_input: str) -> GraphState:
    graph = build_global_agent_graph()
    initial_state: GraphState = {
        "user_input": user_input,
        "is_slash_command": False,
        "command_name": None,
        "command_args": {},
        "plan": [],
        "node_outputs": {},
        "merged_response": "",
        "errors": [],
    }
    return await graph.ainvoke(initial_state)
