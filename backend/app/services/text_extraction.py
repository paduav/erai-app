from __future__ import annotations

from io import BytesIO

from fastapi import HTTPException, UploadFile, status
from PyPDF2 import PdfReader


async def extract_text_from_upload(upload: UploadFile) -> str:
    content = await upload.read()
    if not content:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded file is empty")

    filename = (upload.filename or "").lower()
    content_type = (upload.content_type or "").lower()

    if filename.endswith(".pdf") or content_type == "application/pdf":
        reader = PdfReader(BytesIO(content))
        extracted = "\n".join(page.extract_text() or "" for page in reader.pages).strip()
        if not extracted:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No readable text could be extracted from the PDF",
            )
        return extracted

    try:
        return content.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only UTF-8 text files and PDFs are supported",
        ) from exc
