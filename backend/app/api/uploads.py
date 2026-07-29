from __future__ import annotations

import os
import uuid
from typing import List
from fastapi import APIRouter, File, UploadFile, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.dependencies import get_db_session, get_bootstrap_user

router = APIRouter(prefix="/api")

# Simple upload policy — tuned for Mini App image uploads
MAX_FILES = 6
MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB per file
ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}


@router.post('/uploads')
async def upload_file(
    files: List[UploadFile] | UploadFile = File(...),
    session: AsyncSession = Depends(get_db_session),
    user=Depends(get_bootstrap_user),
):
    """Accepts single or multiple image files and returns URLs under /uploads.

    Validation:
    - Max files: MAX_FILES
    - Max size per file: MAX_FILE_SIZE_BYTES
    - Allowed content-types: ALLOWED_CONTENT_TYPES

    Note: For production consider delegating uploads to S3 or object storage.
    """
    # Normalize to a list
    upload_files = files if isinstance(files, list) else [files]

    if len(upload_files) > MAX_FILES:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Too many files. Max allowed is {MAX_FILES}.")

    base_dir = os.path.join(os.path.dirname(__file__), '..', 'static', 'uploads')
    os.makedirs(base_dir, exist_ok=True)

    urls: List[str] = []

    for upload in upload_files:
        # Basic content-type validation
        content_type = upload.content_type or ""
        if content_type.split(";")[0] not in ALLOWED_CONTENT_TYPES:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"File '{upload.filename}' has unsupported content type '{content_type}'.")

        # Read contents and enforce size limit
        try:
            contents = await upload.read()
        except Exception as exc:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to read file '{upload.filename}': {exc}")

        if len(contents) > MAX_FILE_SIZE_BYTES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File '{upload.filename}' exceeds max size of {MAX_FILE_SIZE_BYTES // (1024*1024)} MB.",
            )

        # Build a safe filename with original extension preserved
        _, ext = os.path.splitext(upload.filename or '')
        ext = ext.lower()
        if ext and not ext.startswith('.'):
            ext = f'.{ext}'
        name = f"{uuid.uuid4().hex}{ext}"
        safe_path = os.path.join(base_dir, name)

        try:
            with open(safe_path, 'wb') as fh:
                fh.write(contents)
        except Exception as exc:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(exc))

        urls.append(f"/uploads/{name}")

    # Always return a consistent list under key 'urls'
    return {"urls": urls}
