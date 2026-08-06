from agent_studio.capabilities.registry import capability_registry
from agent_studio.tools.file_system import FileSystemTool
from agent_studio.tools.shell_executor import ShellExecutorTool
from agent_studio.tools.code_executor import CodeExecutorTool
from agent_studio.tools.web_search import WebSearchTool, CustomWebSearchTool
from agent_studio.tools.document_reader import DocumentReaderTool
from agent_studio.tools.session_context_qa import SessionContextQATool


def register_all_builtins() -> None:
    """Automatically register all core built-in tool capabilities into the central registry."""
    capability_registry.register(FileSystemTool())
    capability_registry.register(ShellExecutorTool())
    capability_registry.register(CodeExecutorTool())
    capability_registry.register(WebSearchTool())
    capability_registry.register(DocumentReaderTool())
    capability_registry.register(SessionContextQATool())


__all__ = [
    "FileSystemTool",
    "ShellExecutorTool",
    "CodeExecutorTool",
    "WebSearchTool",
    "CustomWebSearchTool",
    "DocumentReaderTool",
    "SessionContextQATool",
    "register_all_builtins",
]
