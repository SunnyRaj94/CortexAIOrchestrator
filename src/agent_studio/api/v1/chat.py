from pathlib import Path
from typing import Optional, Dict, Any
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from agent_studio.core.config import load_yaml_config, settings

# from agent_studio.agents.executor import SandboxedAgentExecutor
from agent_studio.core.logging import logger

router = APIRouter()


class ChatStreamRequest(BaseModel):
    conversation_id: str
    message: str
    agent_name: str = "GlobalPlannerAgent"
    file_ids: Optional[list[str]] = []
    user_payload: Optional[Dict[str, Any]] = None


@router.post("/chat/stream")
async def chat_stream(request: ChatStreamRequest, raw_request: Request):
    """Enqueue a new user message into the active session queue for this conversation.
    The persistent GET /conversations/{id}/stream SSE connection will pick it up and
    stream the response back to the client — no new executor is created here.
    """
    from agent_studio.core.session_queue import session_queue_manager

    logger.debug(
        f"[POST /chat/stream] Received message | "
        f"conversation_id={request.conversation_id!r} | "
        f"message={request.message!r} | "
        f"file_ids={request.file_ids!r} | "
        f"agent_name={request.agent_name!r} | "
        f"client={raw_request.client}"
    )

    active_queues = list(session_queue_manager._queues.keys())
    logger.debug(f"[POST /chat/stream] Active session queues: {active_queues}")

    if request.conversation_id not in active_queues:
        logger.warning(
            f"[POST /chat/stream] WARNING — conversation_id={request.conversation_id!r} has NO active "
            f"SSE stream listening. Message will be queued but may not be picked up until a GET /stream opens."
        )

    queue = session_queue_manager.get_queue(request.conversation_id)
    payload = {"message": request.message, "file_ids": request.file_ids or []}
    await queue.put(payload)

    logger.info(
        f"[POST /chat/stream] Message enqueued successfully | "
        f"conversation_id={request.conversation_id!r} | queue_size={queue.qsize()}"
    )

    return {
        "status": "queued",
        "conversation_id": request.conversation_id,
        "message": request.message,
        "file_ids": request.file_ids or [],
    }


@router.get("/conversations/{conversation_id}/stream")
async def chat_get_stream(
    conversation_id: str,
    message: Optional[str] = None,
    q: Optional[str] = None,
    prompt: Optional[str] = None,
    agent_name: str = "GlobalPlannerAgent",
    raw_request: Request = None,
):
    # Only use an initial message if explicitly provided by the client
    user_message = prompt or q or message or None

    logger.info(
        f"[GET /conversations/stream] Opening SSE stream | "
        f"conversation_id={conversation_id!r} | "
        f"initial_message={user_message!r} | "
        f"agent_name={agent_name!r} | "
        f"client={raw_request.client if raw_request else 'unknown'}"
    )

    import re

    snake_agent_name = re.sub(r"(?<!^)(?=[A-Z])", "_", agent_name).lower()
    config_path = settings.get_config_path(f"agents/{snake_agent_name}.yaml")

    logger.debug(
        f"[GET /conversations/stream] Resolved agent config path: {config_path}"
    )

    if not config_path.exists():
        logger.error(
            f"[GET /conversations/stream] Agent config NOT FOUND: {config_path}"
        )
        raise HTTPException(
            status_code=404, detail=f"Agent '{agent_name}' config not found."
        )

    from agent_studio.runtime.agent_runtime import AgentRuntime

    agent_cfg = load_yaml_config(config_path)
    runtime = AgentRuntime(agent_config=agent_cfg)

    logger.info(
        f"[GET /conversations/stream] AgentRuntime created, starting run_stream for conversation_id={conversation_id!r}"
    )

    return StreamingResponse(
        runtime.run_stream(conversation_id=conversation_id, user_input=user_message),
        media_type="text/event-stream",
    )


class LooseMessageRequest(BaseModel):
    message: Optional[str] = None
    prompt: Optional[str] = None
    content: Optional[str] = None
    agent_name: Optional[str] = "GlobalPlannerAgent"
    user_payload: Optional[Dict[str, Any]] = None


@router.post("/conversations/{conversation_id}/stream")
async def chat_post_stream(
    conversation_id: str, request_data: LooseMessageRequest, raw_request: Request
):
    user_message = (
        request_data.prompt or request_data.content or request_data.message or "Hello"
    )
    from agent_studio.core.session_queue import session_queue_manager

    logger.debug(
        f"[POST /conversations/stream] conversation_id={conversation_id!r} | "
        f"message={user_message!r} | client={raw_request.client}"
    )

    active_queues = list(session_queue_manager._queues.keys())
    logger.debug(f"[POST /conversations/stream] Active queues: {active_queues}")

    queue = session_queue_manager.get_queue(conversation_id)
    await queue.put(user_message)

    logger.info(
        f"[POST /conversations/stream] Enqueued | "
        f"conversation_id={conversation_id!r} | queue_size={queue.qsize()}"
    )

    return {
        "status": "queued",
        "conversation_id": conversation_id,
        "message": user_message,
    }


class ChatCompletionMessage(BaseModel):
    role: str
    content: str


class ChatCompletionRequest(BaseModel):
    messages: list[ChatCompletionMessage]


@router.post("/chat/completions")
async def chat_completions(request: ChatCompletionRequest):
    from agent_studio.core.orchestrator import run_orchestrator

    last_msg = request.messages[-1].content if request.messages else ""
    result = await run_orchestrator(last_msg)

    return {
        "id": "chatcmpl-orchestrated",
        "object": "chat.completion",
        "choices": [
            {
                "index": 0,
                "message": {"role": "assistant", "content": result["merged_response"]},
                "finish_reason": "stop",
            }
        ],
    }
