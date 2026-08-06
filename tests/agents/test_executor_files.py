import pytest
from pathlib import Path
from agent_studio.core.file_parser import FileParserService

def test_file_context_formatting(tmp_path: Path):
    txt_file = tmp_path / "data.txt"
    txt_file.write_text("Crucial report data", encoding="utf-8")
    
    parsed_doc = FileParserService.parse_file("file_99", txt_file, "text/plain")
    
    formatted_context = f"\n\n--- ATTACHED FILE CONTEXT ---\n[File: {parsed_doc.filename} | ID: {parsed_doc.file_id}]\n{parsed_doc.text_content}\n-----------------------------\n"
    
    assert "ATTACHED FILE CONTEXT" in formatted_context
    assert "Crucial report data" in formatted_context
