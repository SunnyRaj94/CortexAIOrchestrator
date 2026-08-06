from pathlib import Path
from typing import Dict, Any, Optional
from agent_studio.capabilities.base import Capability, CapabilityType
from agent_studio.core.file_parser import FileParserService
from agent_studio.core.config import PROJECT_ROOT


class DocumentReaderTool(Capability):
    id: str = "document_reader"
    name: str = "Document Reader Tool"
    description: str = (
        "Reads and extracts content from uploaded PDF, Word, Excel, text, or image files attached to the current session."
    )
    type: CapabilityType = CapabilityType.TOOL
    input_schema: Dict[str, str] = {
        "query": "Question or extraction prompt (required)",
        "file_name": "Optional filename to inspect (e.g. candidate_skills.pdf)",
    }
    requires_hitl: bool = False
    base_data_dir: Optional[Path] = None

    def __init__(self, data_dir: Optional[Path] = None, **data):
        super().__init__(**data)
        self.base_data_dir = data_dir or (PROJECT_ROOT / "data" / "sessions")

    async def execute(
        self, inputs: Dict[str, Any], context: Dict[str, Any]
    ) -> Dict[str, Any]:
        conv_id = context.get("conversation_id", "default_session")
        files_dir = self.base_data_dir / conv_id / "files"

        if not files_dir.exists():
            return {
                "status": "error",
                "message": f"No uploaded files directory found for conversation '{conv_id}'.",
            }

        target_name = inputs.get("file_name")
        files_to_read = []
        if target_name:
            matches = [
                f for f in files_dir.glob("*") if target_name.lower() in f.name.lower()
            ]
            files_to_read = matches if matches else list(files_dir.glob("*"))
        else:
            files_to_read = list(files_dir.glob("*"))

        if not files_to_read:
            return {
                "status": "error",
                "message": f"No matching files found in session uploads for '{target_name or 'any'}'.",
            }

        parsed_texts = []
        read_names = []
        for fpath in files_to_read:
            if fpath.is_file():
                doc = FileParserService.parse_file(fpath.name, fpath)
                parsed_texts.append(f"--- File: {doc.filename} ---\n{doc.text_content}")
                read_names.append(doc.filename)

        combined_content = "\n\n".join(parsed_texts)
        return {
            "status": "success",
            "files_read": read_names,
            "content": combined_content,
        }
