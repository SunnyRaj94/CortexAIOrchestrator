import pytest
from pathlib import Path
from agent_studio.core.file_parser import FileParserService, ParsedDocument

def test_parse_plain_text(tmp_path: Path):
    txt_file = tmp_path / "test.txt"
    txt_file.write_text("Hello Agent Studio", encoding="utf-8")
    
    doc = FileParserService.parse_file("file_1", txt_file, "text/plain")
    assert isinstance(doc, ParsedDocument)
    assert doc.file_id == "file_1"
    assert "Hello Agent Studio" in doc.text_content

def test_parse_csv(tmp_path: Path):
    csv_file = tmp_path / "test.csv"
    csv_file.write_text("name,age\nAlice,30\nBob,25", encoding="utf-8")
    
    doc = FileParserService.parse_file("file_2", csv_file, "text/csv")
    assert "Alice" in doc.text_content
    assert "Bob" in doc.text_content

def test_parse_image(tmp_path: Path):
    img_file = tmp_path / "test.png"
    img_file.write_bytes(b"\x89PNG\r\n\x1a\n")
    
    doc = FileParserService.parse_file("file_3", img_file, "image/png")
    assert doc.text_content.startswith("data:image/png;base64,")

