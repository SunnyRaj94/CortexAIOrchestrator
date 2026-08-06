from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional


@dataclass
class StepDefinition:
    step_id: str
    tool_name: str
    tool_input: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ExecutionPlan:
    plan_id: str
    steps: List[StepDefinition] = field(default_factory=list)
    is_slash_command: bool = False
    slash_response: Optional[str] = None
    raw_plan_dict: Optional[Dict[str, Any]] = None
