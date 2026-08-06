from dataclasses import dataclass, field
from typing import List, Dict, Any


@dataclass
class AgentResponse:
    content: str
    artifacts: List[Dict[str, Any]] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
