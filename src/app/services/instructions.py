import json
from typing import Any

from groq import Groq

from src.app.core.config import get_settings
from src.app.schemas.voice import InstructionPayload, InstructionRequest


SYSTEM_PROMPT = """
You route voice commands for an in-memory task API. Return only one valid JSON object,
with exactly these top-level keys: endpoint, method, params. Never return markdown or
explanations. Use these routes and parameter rules:
- list tasks: GET /tasks, params {}
- create: POST /tasks, params {title: string, optional done: boolean}
- replace: PUT /tasks/{task_id}, params {task_id: integer, title: string, done: boolean}
- update or complete: PATCH /tasks/{task_id}, params with task_id and any of title/done
- delete: DELETE /tasks/{task_id}, params {task_id: integer}
The endpoint must be exactly /tasks or /tasks/{task_id}; method must be uppercase.
Infer the intent and values from the user's transcription.
""".strip()


def route_instruction(payload: InstructionRequest) -> InstructionPayload:
    settings = get_settings()
    client = Groq(api_key=settings.groq_api_key)
    completion = client.chat.completions.create(
        model=settings.groq_model,
        temperature=0,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": payload.transcription},
        ],
    )
    content = completion.choices[0].message.content
    if not content:
        raise ValueError("Groq returned an empty instruction")
    return InstructionPayload.model_validate(json.loads(content))


def transcribe_audio(file_name: str, audio: bytes, language: str | None) -> str:
    settings = get_settings()
    client = Groq(api_key=settings.groq_api_key)
    options: dict[str, Any] = {
        "file": (file_name, audio),
        "model": settings.groq_transcription_model,
        "response_format": "json",
    }
    if language:
        options["language"] = language
    result = client.audio.transcriptions.create(**options)
    text = result.text.strip()
    if not text:
        raise ValueError("Groq returned an empty transcription")
    return text