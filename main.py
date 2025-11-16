from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os

import routes_auth
import routes_transcribe

app = FastAPI(
    title="Whisper Transcription API",
    version="1.0.0",
    description="API para transcribir audio a texto usando Whisper con JWT."
)

# CORS básico (ajusta según tu front)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # en producción restringe esto
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rutas
app.include_router(routes_auth.router)
app.include_router(routes_transcribe.router)

@app.get("/health", tags=["health"])
async def health():
    return {"status": "ok"}

# Punto de entrada para uvicorn: uvicorn main:app --host 0.0.0.0 --port 8000
