# tests/unit/test_graph_state.py
from agent_studio.models.graph_state import GraphState, TaskStep, NodeResult


def test_graph_state_structure():
    step: TaskStep = {
        "step_id": "step_1",
        "target_node": "jira",
        "payload": {"query": "test"},
        "dependencies": [],
    }
    node_res: NodeResult = {
        "node_id": "jira",
        "status": "success",
        "data": {"result": "ok"},
        "error_message": None,
    }
    state: GraphState = {
        "user_input": "/jira query",
        "is_slash_command": True,
        "command_name": "jira",
        "command_args": {"query": "test"},
        "plan": [step],
        "node_outputs": {"jira": node_res},
        "merged_response": "ok",
        "errors": [],
    }
    assert state["is_slash_command"] is True
    assert state["node_outputs"]["jira"]["status"] == "success"
