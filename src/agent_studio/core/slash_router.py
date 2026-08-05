from typing import Tuple, Dict, Any
from agent_studio.models.graph_state import NodeResult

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
    guide = COMMAND_GUIDES.get(cmd)
    if not guide:
        return {
            "node_id": f"slash_{cmd}",
            "status": "error",
            "data": None,
            "error_message": f"Unknown slash command '/{cmd}'.",
        }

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
        "data": {"result": f"Executed direct slash command /{cmd} with args {args}"},
        "error_message": None,
    }
