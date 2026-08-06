from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional


@dataclass
class StepResult:
    step_id: str
    output: Any
    success: bool = True
    error: Optional[str] = None


@dataclass
class ExecutionResult:
    run_id: str
    step_results: List[StepResult] = field(default_factory=list)
    success: bool = True
    error: Optional[str] = None
