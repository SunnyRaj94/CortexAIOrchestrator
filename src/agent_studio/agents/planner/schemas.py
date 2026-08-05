from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class ExecutionTask(BaseModel):
    id: str
    title: str
    description: str
    capability_id: str
    capability_type: str
    inputs: Dict[str, Any] = Field(default_factory=dict)
    dependencies: List[str] = Field(default_factory=list)
    requires_hitl: bool = False


class ExecutionPlan(BaseModel):
    goal: str
    intent: str
    needs_hitl: bool = False
    tasks: List[ExecutionTask]
    expected_output: str
