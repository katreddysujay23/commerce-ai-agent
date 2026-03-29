from __future__ import annotations

import json
import shutil
import tempfile
from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile

from app.schemas.chat import ChatContext, ChatRequest, ChatResponse
from app.services.chat_service import ChatService

router = APIRouter()

chat_service = ChatService()
ALLOWED_IMAGE_TYPES = {"image/png", "image/jpeg", "image/jpg"}


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: Request,
    message: str | None = Form(default=None),
    context: str | None = Form(default=None),
    image: UploadFile | None = File(default=None),
) -> ChatResponse:
    content_type = request.headers.get("content-type", "").lower()

    if "multipart/form-data" in content_type:
        parsed_context = _parse_context_json(context)

        temp_file_path: Path | None = None
        try:
            if image is not None:
                if image.content_type not in ALLOWED_IMAGE_TYPES:
                    raise HTTPException(
                        status_code=400,
                        detail="Only PNG and JPEG image uploads are supported.",
                    )

                suffix = Path(image.filename or "upload.jpg").suffix or ".jpg"
                with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
                    shutil.copyfileobj(image.file, temp_file)
                    temp_file_path = Path(temp_file.name)

            chat_request = ChatRequest(
                message=message,
                image_path=str(temp_file_path) if temp_file_path else None,
                context=parsed_context,
            )

            return chat_service.handle_text_message(chat_request)
        finally:
            if image is not None:
                await image.close()

            if temp_file_path and temp_file_path.exists():
                temp_file_path.unlink(missing_ok=True)

    try:
        payload = await request.json()
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Invalid chat request payload.") from exc

    try:
        chat_request = ChatRequest(**payload)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return chat_service.handle_text_message(chat_request)


def _parse_context_json(context_value: str | None) -> ChatContext | None:
    if context_value is None or not context_value.strip():
        return None

    try:
        raw_context = json.loads(context_value)
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=400, detail="Invalid context JSON.") from exc

    if raw_context is None:
        return None

    try:
        return ChatContext(**raw_context)
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Invalid context payload.") from exc