from fastapi import APIRouter, HTTPException, Request, status

from src.app.schemas.voice import InstructionRequest, TranscribeFlowResponse
from src.app.services.executor import execute_instruction
from src.app.services.instructions import route_instruction, transcribe_audio
from src.app.utils.language import normalize_transcription_language

router = APIRouter(tags=["transcribe"])


@router.get("/")
async def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/transcribe", response_model=TranscribeFlowResponse)
async def transcribe_and_run_flow(request: Request) -> TranscribeFlowResponse:
    content_type = request.headers.get("content-type", "")
    if content_type.startswith("application/json"):
        body = await request.json()
        transcription = InstructionRequest.model_validate(body).transcription
    elif content_type.startswith("multipart/form-data"):
        form = await request.form()
        uploaded_file = form.get("file")
        if not hasattr(uploaded_file, "read"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="A 'file' upload is required")
        audio = await uploaded_file.read()
        if not audio:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="The uploaded file is empty")
        language = normalize_transcription_language(form.get("language"))
        transcription = transcribe_audio(uploaded_file.filename or "command.webm", audio, language)
    else:
        raise HTTPException(status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, detail="Use JSON or multipart/form-data")

    instruction = route_instruction(InstructionRequest(transcription=transcription))
    result = execute_instruction(instruction.endpoint, instruction.method, instruction.params)
    return TranscribeFlowResponse(transcription=transcription, instruction=instruction, result=result)
