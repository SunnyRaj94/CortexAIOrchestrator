import asyncio
from typing import Dict, Any, Optional


class HITLManager:
    def __init__(self):
        # Maps request_id -> { "event": asyncio.Event, "approved": bool, "tool_name": str, "args": dict }
        self.pending_requests: Dict[str, Dict[str, Any]] = {}

    def create_request(
        self, request_id: str, tool_name: str, args: Dict[str, Any]
    ) -> asyncio.Event:
        event = asyncio.Event()
        self.pending_requests[request_id] = {
            "event": event,
            "approved": False,
            "tool_name": tool_name,
            "args": args,
        }
        return event

    def resolve_request(self, request_id: str, approved: bool):
        if request_id in self.pending_requests:
            self.pending_requests[request_id]["approved"] = approved
            self.pending_requests[request_id]["event"].set()

    def pop_request(self, request_id: str) -> Optional[Dict[str, Any]]:
        return self.pending_requests.pop(request_id, None)

    def get_request(self, request_id: str) -> Optional[Dict[str, Any]]:
        return self.pending_requests.get(request_id)


hitl_manager = HITLManager()
