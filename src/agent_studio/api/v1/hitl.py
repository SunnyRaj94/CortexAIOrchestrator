from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
from agent_studio.core.hitl import hitl_manager

router = APIRouter()


class HITLApprovalRequest(BaseModel):
    request_id: Optional[str] = None
    hitl_id: Optional[str] = None
    approved: Optional[bool] = None
    response: Optional[Dict[str, Any]] = None


@router.get("/hitl/requests")
async def list_hitl_requests() -> List[Dict[str, Any]]:
    results = []
    for req_id, details in hitl_manager.pending_requests.items():
        results.append(
            {
                "request_id": req_id,
                "tool_name": details["tool_name"],
                "args": details["args"],
                "resolved": details["event"].is_set(),
                "approved": details["approved"],
            }
        )
    return results


@router.post("/hitl/approve")
async def approve_hitl(payload: HITLApprovalRequest):
    req_id = payload.request_id or payload.hitl_id
    if not req_id:
        raise HTTPException(status_code=400, detail="Missing request_id or hitl_id")

    req = hitl_manager.get_request(req_id)
    if not req:
        raise HTTPException(
            status_code=404, detail=f"HITL request ID '{req_id}' not found"
        )

    is_approved = False
    if payload.approved is not None:
        is_approved = bool(payload.approved)
    elif payload.response and isinstance(payload.response, dict):
        resp_val = str(payload.response.get("response", "")).strip().lower()
        is_approved = resp_val in ["yes", "true", "1", "approved", "allow"]

    hitl_manager.resolve_request(req_id, is_approved)
    return {"status": "resolved", "approved": is_approved, "request_id": req_id}
