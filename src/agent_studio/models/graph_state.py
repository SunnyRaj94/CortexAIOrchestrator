from typing import Dict, Any, List, Optional
from typing_extensions import TypedDict


class TaskStep(TypedDict):
    step_id: str
    target_node: str
    payload: Dict[str, Any]
    dependencies: List[str]


class NodeResult(TypedDict):
    node_id: str
    status: str  # success, error, skipped
    data: Any
    error_message: Optional[str]


class GraphState(TypedDict):
    user_input: str
    is_slash_command: bool
    command_name: Optional[str]
    command_args: Dict[str, Any]
    plan: List[TaskStep]
    node_outputs: Dict[str, NodeResult]
    merged_response: str
    errors: List[Dict[str, Any]]
