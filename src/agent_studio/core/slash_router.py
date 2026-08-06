from typing import Tuple, Dict, Any
from agent_studio.models.graph_state import NodeResult
from agent_studio.core.entity_registry import entity_registry

COMMAND_GUIDES = {
    "jira": {
        "usage": "/jira <create|search> --summary <text>",
        "examples": [
            "/jira create --summary 'Fix login bug'",
            "/jira search --query 'auth'",
        ],
    },
    "python": {
        "usage": "/python --code <code>",
        "examples": ["/python --code 'print(2+2)'"],
    },
}


def is_slash_command(text: str) -> bool:
    return text.strip().startswith("/")


def parse_slash_command(text: str) -> Tuple[str, Dict[str, Any]]:
    tokens = text.strip().split()
    cmd = tokens[0].lstrip("/")
    args: Dict[str, Any] = {}
    if len(tokens) > 1:
        args["action"] = tokens[1]
    for i in range(1, len(tokens)):
        if tokens[i].startswith("--") and i + 1 < len(tokens):
            key = tokens[i].lstrip("-")
            args[key] = tokens[i + 1].strip("'\"")
    return cmd, args


def execute_slash_command(cmd: str, args: Dict[str, Any]) -> NodeResult:
    # 1. Built-in hardcoded command guides
    guide = COMMAND_GUIDES.get(cmd)
    if guide:
        if cmd == "jira" and args.get("action") == "create" and "summary" not in args:
            return {
                "node_id": f"slash_{cmd}",
                "status": "error",
                "data": None,
                "error_message": f"Invalid parameters for '/jira create'. Missing required flag '--summary'.\nUsage syntax: {guide['usage']}\nExamples:\n- "
                + "\n- ".join(guide["examples"]),
            }
        return {
            "node_id": f"slash_{cmd}",
            "status": "success",
            "data": {
                "result": f"Executed direct slash command /{cmd} with args {args}"
            },
            "error_message": None,
        }

    # 2. Dynamic entity lookup (Agent, Tool, MCP)
    try:
        entity = entity_registry.lookup_entity(cmd)
    except ValueError as ve:
        return {
            "node_id": f"slash_{cmd}",
            "status": "error",
            "data": None,
            "error_message": str(ve),
        }

    if entity:
        return {
            "node_id": f"slash_{cmd}",
            "status": "success",
            "data": {
                "result": f"Executed shortcut for {entity['type']} '{entity['name']}' with args {args}"
            },
            "error_message": None,
        }

    # 3. Fast-path unknown error
    return {
        "node_id": f"slash_{cmd}",
        "status": "error",
        "data": None,
        "error_message": f"Unknown slash command or entity '/{cmd}'. Run `/help`, `/agents`, `/tools`, or `/mcps` to see available entities.",
    }
