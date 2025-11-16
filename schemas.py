from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List, Dict, Any


# User schemas
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    username: str
    password: str


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    is_active: bool
    is_admin: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str
    expires_in: int


class ApiKeyResponse(BaseModel):
    api_key: str
    message: str


# Transcription schemas
class TranscriptionResponse(BaseModel):
    text: str
    language: Optional[str]
    duration: Optional[float]
    model_used: str
    segments: List[Dict[str, Any]]
    tokens: Optional[int]
    processing_time: float


class TranscriptionWithSpeakers(TranscriptionResponse):
    speakers: List[str]
    num_speakers: int


class TranscriptionHistory(BaseModel):
    id: int
    filename: str
    model_used: str
    language: Optional[str]
    duration: Optional[float]
    created_at: datetime
    has_diarization: bool
    num_speakers: Optional[int]
    
    class Config:
        from_attributes = True


# Stats schemas
class UserStats(BaseModel):
    total_transcriptions: int
    total_minutes: float
    this_month_transcriptions: int
    this_month_minutes: float
    models_used: Dict[str, int]
    languages: Dict[str, int]


class AdminStats(BaseModel):
    total_users: int
    active_users_today: int
    transcriptions_today: int
    transcriptions_this_month: int
    avg_processing_time: float
    total_audio_minutes: float
    models_distribution: Dict[str, int]
