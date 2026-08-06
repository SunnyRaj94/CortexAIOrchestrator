import uuid
from pathlib import Path
from typing import List, Optional, Union
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Query
from pydantic import BaseModel
from agent_studio.core.logging import logger

router = APIRouter()

BASE_STORAGE_DIR = Path("data/sessions")


class FileMetadata(BaseModel):
    file_id: str
    filename: str
    content_type: str
    size_bytes: int
    path: str


class FileUploadResponse(BaseModel):
    status: str
    files: List[FileMetadata]


@router.post("/files/upload", response_model=FileUploadResponse)
async def upload_files(
    conversation_id: Optional[str] = Query(
        None, description="Active conversation session ID"
    ),
    conversation_id_form: Optional[str] = Form(None, alias="conversation_id"),
    files: Optional[Union[UploadFile, List[UploadFile]]] = File(None),
    file: Optional[Union[UploadFile, List[UploadFile]]] = File(None),
):
    target_conv_id = conversation_id or conversation_id_form or "default_session"

    all_uploads: List[UploadFile] = []
    for item in [files, file]:
        if item is not None:
            if isinstance(item, list):
                all_uploads.extend(item)
            else:
                all_uploads.append(item)

    if not all_uploads:
        raise HTTPException(status_code=400, detail="No files provided in request.")

    session_dir = BASE_STORAGE_DIR / target_conv_id / "files"
    session_dir.mkdir(parents=True, exist_ok=True)

    uploaded_metadata: List[FileMetadata] = []

    for upload_file in all_uploads:
        file_id = f"file_{uuid.uuid4().hex[:8]}"
        safe_filename = f"{file_id}_{upload_file.filename}"
        dest_path = session_dir / safe_filename

        content = await upload_file.read()
        dest_path.write_bytes(content)

        metadata = FileMetadata(
            file_id=file_id,
            filename=upload_file.filename,
            content_type=upload_file.content_type or "application/octet-stream",
            size_bytes=len(content),
            path=str(dest_path),
        )
        uploaded_metadata.append(metadata)

        logger.info(
            f"[POST /files/upload] Uploaded file: {upload_file.filename} -> {dest_path}"
        )

    return FileUploadResponse(status="success", files=uploaded_metadata)
