from dataclasses import dataclass
from pathlib import Path
from agent_studio.core.logging import logger


@dataclass
class ParsedDocument:
    file_id: str
    filename: str
    content_type: str
    text_content: str


class FileParserService:
    @staticmethod
    def parse_file(
        file_id: str, file_path: Path, content_type: str = ""
    ) -> ParsedDocument:
        filename = file_path.name
        ext = file_path.suffix.lower()
        text_content = ""

        try:
            if ext in [
                ".txt",
                ".log",
                ".md",
                ".json",
                ".py",
                ".js",
                ".ts",
                ".yml",
                ".yaml",
                ".xml",
                ".html",
                ".sh",
            ]:
                text_content = file_path.read_text(encoding="utf-8", errors="ignore")
            elif ext == ".csv":
                try:
                    import pandas as pd

                    df = pd.read_csv(file_path)
                    text_content = (
                        f"--- CSV Data Preview ({len(df)} rows) ---\n"
                        + df.head(50).to_markdown()
                    )
                except ImportError:
                    text_content = file_path.read_text(
                        encoding="utf-8", errors="ignore"
                    )
            elif ext in [".xlsx", ".xls"]:
                try:
                    import pandas as pd

                    excel_file = pd.ExcelFile(file_path)
                    sheets_text = []
                    for sheet in excel_file.sheet_names:
                        df = pd.read_excel(file_path, sheet_name=sheet)
                        sheets_text.append(
                            f"Sheet '{sheet}' ({len(df)} rows):\n"
                            + df.head(30).to_markdown()
                        )
                    text_content = "\n\n".join(sheets_text)
                except Exception as e:
                    text_content = f"[Excel Parsing Failed: {str(e)}]"
            elif ext == ".pdf":
                try:
                    import pypdf

                    reader = pypdf.PdfReader(file_path)
                    pages = [
                        f"--- Page {i+1} ---\n{page.extract_text()}"
                        for i, page in enumerate(reader.pages)
                    ]
                    text_content = "\n\n".join(pages)
                except Exception as e:
                    text_content = f"[PDF Parsing Failed: {str(e)}]"
            elif ext == ".docx":
                try:
                    import docx

                    doc = docx.Document(file_path)
                    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
                    text_content = "\n".join(paragraphs)
                except Exception as e:
                    text_content = f"[DOCX Parsing Failed: {str(e)}]"
            elif ext == ".pptx":
                try:
                    import pptx

                    prs = pptx.Presentation(file_path)
                    slides = []
                    for idx, slide in enumerate(prs.slides):
                        texts = [
                            shape.text
                            for shape in slide.shapes
                            if hasattr(shape, "text") and shape.text.strip()
                        ]
                        slides.append(f"--- Slide {idx+1} ---\n" + "\n".join(texts))
                    text_content = "\n\n".join(slides)
                except Exception as e:
                    text_content = f"[PPTX Parsing Failed: {str(e)}]"
            elif ext in [".png", ".jpg", ".jpeg", ".webp"]:
                import base64
                import io

                try:
                    from PIL import Image

                    img = Image.open(file_path)
                    img.thumbnail((1024, 1024))
                    if img.mode in ("RGBA", "P"):
                        img = img.convert("RGB")
                    buffer = io.BytesIO()
                    img.save(buffer, format="JPEG", quality=80)
                    encoded_b64 = base64.b64encode(buffer.getvalue()).decode("utf-8")
                    text_content = f"data:image/jpeg;base64,{encoded_b64}"
                except Exception:
                    encoded_b64 = base64.b64encode(file_path.read_bytes()).decode(
                        "utf-8"
                    )
                    mime_type = (
                        "image/png"
                        if ext == ".png"
                        else "image/jpeg" if ext in [".jpg", ".jpeg"] else "image/webp"
                    )
                    text_content = f"data:{mime_type};base64,{encoded_b64}"
            else:
                text_content = file_path.read_text(encoding="utf-8", errors="ignore")
        except Exception as e:
            logger.error(f"Error parsing file {file_path}: {e}")
            text_content = f"[Error reading file content: {str(e)}]"

        return ParsedDocument(
            file_id=file_id,
            filename=filename,
            content_type=content_type,
            text_content=text_content,
        )
