import os
import time
from datetime import datetime, timezone
from tempfile import NamedTemporaryFile
from typing import Optional, Dict, Any

import whisper
import tiktoken
import soundfile as sf
from jose import jwt, JWTError
from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile,
    status,
)
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

router = APIRouter(prefix="/v1", tags=["transcription"])

# Config JWT (debe coincidir con routes_auth.py)
JWT_SECRET = os.getenv("JWT_SECRET", "change_me_in_production")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")

# Config Whisper
DEFAULT_WHISPER_MODEL_NAME = os.getenv("WHISPER_MODEL_NAME", "small")

# Tamaño máximo de archivo en MB (simple check)
MAX_AUDIO_SIZE_MB = float(os.getenv("MAX_AUDIO_SIZE_MB", "25"))

# Cache de modelos Whisper para no recargar en cada request
_model_cache: Dict[str, Any] = {}

# Tokenizer global para métricas de tokens
_encoding = tiktoken.get_encoding("cl100k_base")

security = HTTPBearer(auto_error=False)


class TokenMetrics(BaseModel):
    input_tokens: int
    output_tokens: int
    chars: int
    processing_time_ms: int


class TranscriptionResponse(BaseModel):
    text: str
    language: Optional[str] = None
    duration_seconds: Optional[float] = None
    model: str
    task: str
    metrics: TokenMetrics
    timestamp_utc: str


def get_whisper_model(model_name: str):
    """
    Carga el modelo de Whisper y lo deja en cache.
    """
    name = model_name or DEFAULT_WHISPER_MODEL_NAME
    if name not in _model_cache:
        # Se carga una sola vez por proceso
        _model_cache[name] = whisper.load_model(name)
    return _model_cache[name]


def count_tokens(text: str) -> int:
    """
    Cuenta tokens usando tiktoken (cl100k_base).
    Esto es solo una métrica aproximada del tamaño del texto.
    """
    return len(_encoding.encode(text))


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> str:
    """
    Dependencia para validar el Bearer token.
    Devuelve el 'sub' del token si es válido.
    """
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )

    token = credentials.credentials
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        subject: str = payload.get("sub")
        if subject is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload",
            )
        return subject
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )


@router.post("/transcribe", response_model=TranscriptionResponse)
async def transcribe_audio(
    file: UploadFile = File(..., description="Archivo de audio a transcribir"),
    language: Optional[str] = Form(
        None,
        description="Idioma ISO (ej. 'es', 'en'). Si no se envía, Whisper detecta.",
    ),
    task: str = Form(
        "transcribe",
        description="Tarea de Whisper: 'transcribe' o 'translate'.",
    ),
    model: Optional[str] = Form(
        None,
        description="Nombre del modelo Whisper (tiny, base, small, medium, large, etc.). Si no se envía, usa el modelo por defecto.",
    ),
    current_user: str = Depends(get_current_user),
):
    """
    Endpoint protegido por JWT:
    - Recibe un archivo de audio (multipart/form-data).
    - Lo transcribe con Whisper.
    - NO guarda el audio de forma persistente.
    - Devuelve texto + métricas aproximadas de tokens.
    """

    # Validar tamaño del archivo (si el cliente envía Content-Length será más preciso,
    # pero aquí lo hacemos cuando lo recibimos en memoria).
    file_content = await file.read()
    size_mb = len(file_content) / (1024 * 1024)
    if size_mb > MAX_AUDIO_SIZE_MB:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large. Max {MAX_AUDIO_SIZE_MB} MB.",
        )

    # Guardar en temporal
    suffix = "." + (file.filename.split(".")[-1] if "." in file.filename else "tmp")
    with NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(file_content)
        tmp_path = tmp.name

    start_time = time.perf_counter()
    try:
        # Cargar/obtener modelo
        whisper_model = get_whisper_model(model or DEFAULT_WHISPER_MODEL_NAME)

        # Llamada a Whisper
        result = whisper_model.transcribe(
            tmp_path,
            language=language if language else None,
            task=task,
        )

        text = result.get("text", "").strip()
        detected_language = result.get("language")  # depende de la versión de whisper

        if not text:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Transcription failed or returned empty text.",
            )

        # Duración aproximada del audio
        duration_seconds = None
        try:
            data, samplerate = sf.read(tmp_path)
            duration_seconds = len(data) / float(samplerate)
        except Exception:
            # Si falla, omitimos duración
            duration_seconds = None

        # Métricas de tokens
        output_tokens = count_tokens(text)
        input_tokens = output_tokens  # definición de la API: usamos el mismo valor

        processing_time_ms = int((time.perf_counter() - start_time) * 1000)

        metrics = TokenMetrics(
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            chars=len(text),
            processing_time_ms=processing_time_ms,
        )

        return TranscriptionResponse(
            text=text,
            language=detected_language or language,
            duration_seconds=duration_seconds,
            model=model or DEFAULT_WHISPER_MODEL_NAME,
            task=task,
            metrics=metrics,
            timestamp_utc=datetime.now(timezone.utc).isoformat(),
        )
    finally:
        # Borramos el archivo temporal SIEMPRE (sin guardar audio)
        try:
            os.remove(tmp_path)
        except Exception:
            pass
