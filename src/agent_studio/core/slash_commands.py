"""
Slash Command Registry for Agent Studio.

Commands are intercepted before reaching the LLM.
- 'direct' commands return structured event payloads immediately.
- 'llm_assisted' commands rewrite the user prompt and inject extra context before LLM call.
"""

import os
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional
from dataclasses import dataclass, field

from agent_studio.core.logging import logger


@dataclass
class SlashCommand:
    name: str
    description: str
    usage: str
    needs_llm: (
        bool  # True = reformats prompt for LLM; False = returns direct event payload
    )
    handler: (
        Callable  # (args: str, context: dict) -> List[Dict] (list of event payloads)
    )
    aliases: List[str] = field(default_factory=list)


class SlashCommandRegistry:
    def __init__(self):
        self._commands: Dict[str, SlashCommand] = {}

    def register(self, cmd: SlashCommand):
        self._commands[cmd.name] = cmd
        for alias in cmd.aliases:
            self._commands[alias] = cmd

    def get(self, name: str) -> Optional[SlashCommand]:
        return self._commands.get(name.lower())

    def all_commands(self) -> List[SlashCommand]:
        seen = set()
        result = []
        for cmd in self._commands.values():
            if cmd.name not in seen:
                seen.add(cmd.name)
                result.append(cmd)
        return result

    def parse(self, raw_input: str):
        """Returns (command_name, args_string) or (None, raw_input) if not a slash command."""
        stripped = raw_input.strip()
        if not stripped.startswith("/"):
            return None, raw_input
        parts = stripped.split(maxsplit=1)
        cmd_name = parts[0].lower()
        args = parts[1] if len(parts) > 1 else ""
        return cmd_name, args


# ─────────────────────────────────────────
# Command Handlers
# ─────────────────────────────────────────


def _handle_help(args: str, context: dict) -> List[Dict[str, Any]]:
    registry: SlashCommandRegistry = context["registry"]
    lines = [
        "### 📚 Available Commands",
        "",
        "| Command | Description | Direct Usage |",
        "|---|---|---|",
    ]
    for cmd in sorted(registry.all_commands(), key=lambda c: c.name):
        lines.append(f"| `{cmd.name}` | {cmd.description} | `{cmd.usage}` |")
    lines.append(
        "\n💡 *Tip: Run `/agents`, `/tools`, or `/mcps` for specialized breakdowns.*"
    )
    text = "\n".join(lines)
    return [
        {
            "event_type": "system_message",
            "status": "completed",
            "payload": {
                "content": text,
                "text": text,
                "source": "slash_command:/help",
            },
        }
    ]


def _handle_agents(args: str, context: dict) -> Any:
    if args.strip():
        return _handle_agent_run(args, context)

    from agent_studio.core.entity_registry import entity_registry

    agents = entity_registry.get_agents()
    lines = [
        "### 🤖 Configured Agents",
        "",
        "| Agent Name | Description | Direct Usage |",
        "|---|---|---|",
    ]
    for a in agents:
        lines.append(f"| `{a['name']}` | {a['description']} | `{a['usage']}` |")

    text = "\n".join(lines) if agents else "No agent configurations found."
    return [
        {
            "event_type": "system_message",
            "status": "completed",
            "payload": {
                "content": text,
                "text": text,
                "source": "slash_command:/agents",
                "data": agents,
            },
        }
    ]


def _handle_agent_run(args: str, context: dict) -> Any:
    from agent_studio.core.config import settings, load_yaml_config

    parts = args.strip().split(maxsplit=1)
    if len(parts) < 2:
        return "[SLASH_ERROR] Usage: /agent <agent_name> <message>\nExample: /agent research_agent what is the weather in Delhi?"

    agent_name = parts[0].lower().replace("-", "_")
    user_message = parts[1]

    config_path = Path("configs") / settings.APP_ENV / "agents" / f"{agent_name}.yaml"
    if not config_path.exists():
        return f"[SLASH_ERROR] Agent configuration '{agent_name}' not found."

    try:
        agent_cfg = load_yaml_config(config_path)
        logger.info(f"[slash:/agent] Loaded agent '{agent_name}' configuration")
    except Exception as e:
        logger.warning(
            f"[slash:/agent] Failed to load agent config '{agent_name}': {e}"
        )
        return (
            f"[SLASH_ERROR] Failed to load agent configuration '{agent_name}': {str(e)}"
        )

    return {
        "target_agent": agent_name,
        "config": agent_cfg,
        "user_message": user_message,
    }


def _handle_tools(args: str, context: dict) -> List[Dict[str, Any]]:
    from agent_studio.core.entity_registry import entity_registry

    tools_list = entity_registry.get_tools()
    lines = [
        "### 🛠️ Registered Tools",
        "",
        "| Tool Name | Capability Description | Direct Usage |",
        "|---|---|---|",
    ]
    for t in tools_list:
        lines.append(f"| `{t['name']}` | {t['description']} | `{t['usage']}` |")

    text = "\n".join(lines)
    return [
        {
            "event_type": "system_message",
            "status": "completed",
            "payload": {
                "content": text,
                "text": text,
                "source": "slash_command:/tools",
                "data": tools_list,
            },
        }
    ]


def _handle_mcp(args: str, context: dict) -> List[Dict[str, Any]]:
    from agent_studio.core.entity_registry import entity_registry

    mcps = entity_registry.get_mcps()
    lines = [
        "### 🔌 Active MCP Servers",
        "",
        "| MCP Server | Capability Description | Direct Usage |",
        "|---|---|---|",
    ]
    for m in mcps:
        lines.append(f"| `{m['name']}` | {m['description']} | `{m['usage']}` |")

    text = "\n".join(lines) if mcps else "No active MCP server connections."
    return [
        {
            "event_type": "system_message",
            "status": "completed",
            "payload": {
                "content": text,
                "text": text,
                "source": "slash_command:/mcp",
                "data": mcps,
            },
        }
    ]


def _handle_status(args: str, context: dict) -> List[Dict[str, Any]]:
    from agent_studio.core.session_queue import session_queue_manager
    from agent_studio.core.config import settings

    active_queues = session_queue_manager.active_queue_ids()
    db_exists = Path(settings.SQLITE_DB_PATH).exists()
    log_exists = Path(settings.LOG_FILE_PATH).exists()
    status_data = {
        "env": settings.APP_ENV,
        "active_conversations": active_queues,
        "active_conversation_count": len(active_queues),
        "sqlite_db": settings.SQLITE_DB_PATH,
        "sqlite_db_exists": db_exists,
        "log_file": settings.LOG_FILE_PATH,
        "log_file_exists": log_exists,
    }
    lines = [
        "**System Status**",
        f"• Environment: `{settings.APP_ENV}`",
        f"• Active conversations: `{len(active_queues)}` — {active_queues}",
        f"• SQLite DB: `{settings.SQLITE_DB_PATH}` ({'✅ exists' if db_exists else '❌ missing'})",
        f"• Log file: `{settings.LOG_FILE_PATH}` ({'✅ exists' if log_exists else '❌ missing'})",
    ]
    text = "\n".join(lines)
    return [
        {
            "event_type": "system_message",
            "status": "completed",
            "payload": {
                "content": text,
                "text": text,
                "source": "slash_command:/status",
                "data": status_data,
            },
        }
    ]


def _handle_clear(args: str, context: dict) -> List[Dict[str, Any]]:
    """Signals the frontend to clear visible events. Does not delete DB records."""
    text = "Conversation view cleared."
    return [
        {
            "event_type": "clear_conversation",
            "status": "completed",
            "payload": {
                "content": text,
                "text": text,
                "source": "slash_command:/clear",
            },
        }
    ]


def _handle_history(args: str, context: dict) -> List[Dict[str, Any]]:
    messages = context.get("messages", [])
    lines = ["**Conversation History**"]
    for i, msg in enumerate(messages):
        role = type(msg).__name__.replace("Message", "")
        content_preview = str(getattr(msg, "content", ""))[:120]
        lines.append(
            f"`[{i}] {role}:` {content_preview}{'...' if len(str(getattr(msg,'content',''))) > 120 else ''}"
        )
    if len(lines) == 1:
        lines.append("No messages in current context yet.")
    return [
        {
            "event_type": "system_message",
            "status": "completed",
            "payload": {"text": "\n".join(lines), "source": "slash_command:/history"},
        }
    ]


# ─── LLM-assisted commands ───────────────────────────────


def _handle_summarize(args: str, context: dict) -> str:
    """Returns a rewritten prompt injected into the LLM pipeline."""
    messages = context.get("messages", [])
    convo_text = "\n".join(
        f"{type(m).__name__}: {getattr(m, 'content', '')}" for m in messages
    )
    return (
        f"Please provide a concise summary of the following conversation so far:\n\n"
        f"{convo_text}\n\n"
        f"Keep the summary brief and highlight key topics, decisions, and outcomes."
    )


def _handle_explain(args: str, context: dict) -> str:
    topic = args.strip() or "the previous response"
    return f"Please explain the following in simple, beginner-friendly terms with examples: {topic}"


def _handle_tldr(args: str, context: dict) -> str:
    messages = context.get("messages", [])
    last_agent_content = ""
    for msg in reversed(messages):
        if type(msg).__name__ == "AIMessage" and getattr(msg, "content", ""):
            last_agent_content = msg.content
            break
    return (
        f"Give a one-paragraph TL;DR of this:\n\n{last_agent_content}"
        if last_agent_content
        else "Give a one-paragraph TL;DR of the conversation so far."
    )


# ─────────────────────────────────────────
# Build & Export Registry
# ─────────────────────────────────────────


def build_registry() -> SlashCommandRegistry:
    registry = SlashCommandRegistry()

    registry.register(
        SlashCommand(
            name="/help",
            description="List all available slash commands",
            usage="/help",
            needs_llm=False,
            handler=_handle_help,
            aliases=["/?"],
        )
    )
    registry.register(
        SlashCommand(
            name="/agents",
            description="List all available agent configurations",
            usage="/agents",
            needs_llm=False,
            handler=_handle_agents,
        )
    )
    registry.register(
        SlashCommand(
            name="/agent",
            description="Run a specific agent for a single turn",
            usage="/agent <agent_name> <message>",
            needs_llm=True,
            handler=_handle_agent_run,
            aliases=["/run"],
        )
    )
    registry.register(
        SlashCommand(
            name="/tools",
            description="List all registered tools available to the agent",
            usage="/tools",
            needs_llm=False,
            handler=_handle_tools,
        )
    )
    registry.register(
        SlashCommand(
            name="/mcp",
            description="List all active MCP server connections",
            usage="/mcp",
            needs_llm=False,
            handler=_handle_mcp,
        )
    )
    registry.register(
        SlashCommand(
            name="/status",
            description="Show system health — active queues, DB, log paths",
            usage="/status",
            needs_llm=False,
            handler=_handle_status,
        )
    )
    registry.register(
        SlashCommand(
            name="/clear",
            description="Clear the visible conversation events in the UI",
            usage="/clear",
            needs_llm=False,
            handler=_handle_clear,
        )
    )
    registry.register(
        SlashCommand(
            name="/history",
            description="Show the in-memory LLM message context for this session",
            usage="/history",
            needs_llm=False,
            handler=_handle_history,
        )
    )
    registry.register(
        SlashCommand(
            name="/summarize",
            description="Ask the LLM to summarize the conversation so far",
            usage="/summarize",
            needs_llm=True,
            handler=_handle_summarize,
            aliases=["/summary"],
        )
    )
    registry.register(
        SlashCommand(
            name="/explain",
            description="Ask the LLM to explain a topic in simple terms",
            usage="/explain <topic>",
            needs_llm=True,
            handler=_handle_explain,
        )
    )
    registry.register(
        SlashCommand(
            name="/tldr",
            description="Ask the LLM for a one-paragraph TL;DR of the last response",
            usage="/tldr",
            needs_llm=True,
            handler=_handle_tldr,
        )
    )

    return registry


# Singleton registry instance
slash_registry = build_registry()
