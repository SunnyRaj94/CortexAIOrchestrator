from pathlib import Path
from typing import Dict, Any, Optional, Union
from agent_studio.runtime.pipeline.base import BaseProcessor
from agent_studio.runtime.domain.request import ExecutionRequest, AttachmentContext
from agent_studio.providers.session.sqlite_session import SQLiteSessionManager
from agent_studio.core.file_parser import FileParserService
from agent_studio.core.logging import logger


class InputProcessor(BaseProcessor):
    def __init__(self, session_manager: Optional[SQLiteSessionManager] = None):
        self.session_manager = session_manager or SQLiteSessionManager()

    async def process(
        self,
        conversation_id: str,
        session_id: str,
        run_id: str,
        user_input: Union[str, Dict[str, Any]],
        agent_config: Dict[str, Any],
    ) -> ExecutionRequest:
        user_text = ""
        file_ids = []
        if isinstance(user_input, dict):
            user_text = user_input.get("message", "")
            file_ids = user_input.get("file_ids", [])
        else:
            user_text = str(user_input or "")

        # Hydrate chat history
        past_history = (
            await self.session_manager.get_chat_history(conversation_id) or []
        )

        # File Parsing & Attachments Context
        session_files_dir = Path("data/sessions") / conversation_id / "files"
        attachments = []
        file_contexts = []

        if session_files_dir.exists():
            all_session_files = sorted(
                session_files_dir.glob("*"),
                key=lambda p: p.stat().st_mtime,
                reverse=True,
            )
            for fpath in all_session_files:
                if fpath.is_file() and not fpath.name.startswith("."):
                    try:
                        parsed_doc = FileParserService.parse_file(
                            file_id=fpath.stem, file_path=fpath
                        )
                        content = (
                            parsed_doc.text_content
                            if hasattr(parsed_doc, "text_content")
                            else str(parsed_doc)
                        )
                        if content:
                            file_contexts.append(
                                f"--- Attachment: {fpath.name} ---\n{content}"
                            )
                            attachments.append(
                                AttachmentContext(
                                    file_id=fpath.stem, path=str(fpath), content=content
                                )
                            )
                    except Exception as e:
                        logger.error(
                            f"[InputProcessor] Error parsing attachment {fpath}: {e}"
                        )

        final_query = user_text
        if file_contexts:
            context_block = "\n\n".join(file_contexts)
            final_query = f"{user_text}\n\n[Uploaded Files Context]:\n{context_block}"

        # Persist user message event into session database
        if user_text and hasattr(self.session_manager, "add_event"):
            from agent_studio.models.events import EventEnvelope
            import uuid

            evt = EventEnvelope(
                event_id=f"evt_{uuid.uuid4().hex[:8]}",
                event_type="user_message",
                session_id=conversation_id,
                conversation_id=conversation_id,
                run_id=run_id,
                status="completed",
                payload={"role": "user", "content": user_text},
            )
            res = self.session_manager.add_event(conversation_id, evt)
            if hasattr(res, "__await__"):
                await res

        return ExecutionRequest(
            conversation_id=conversation_id,
            session_id=session_id,
            run_id=run_id,
            query=final_query,
            attachments=attachments,
            chat_history=past_history,
            metadata={"agent_config": agent_config, "raw_user_input": user_text},
        )
