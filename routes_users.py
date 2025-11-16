from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import models
import schemas
from database import get_db
from routes_auth import get_current_user

router = APIRouter(prefix="/users", tags=["users"])


@router.post("/register", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
async def register_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    """Registrar un nuevo usuario"""
    # Verificar si el username ya existe
    if db.query(models.User).filter(models.User.username == user.username).first():
        raise HTTPException(status_code=400, detail="Username already registered")
    
    # Verificar si el email ya existe
    if db.query(models.User).filter(models.User.email == user.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Crear usuario
    hashed_password = models.User.hash_password(user.password)
    db_user = models.User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_password
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return db_user


@router.get("/me", response_model=schemas.UserResponse)
async def get_current_user_info(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obtener información del usuario actual"""
    user = db.query(models.User).filter(models.User.username == current_user["sub"]).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.post("/api-key", response_model=schemas.ApiKeyResponse)
async def generate_api_key(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generar una nueva API key para el usuario actual"""
    user = db.query(models.User).filter(models.User.username == current_user["sub"]).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    api_key = user.generate_api_key()
    db.commit()
    
    return {
        "api_key": api_key,
        "message": "API key generated successfully. Store it securely, it won't be shown again."
    }


@router.get("/transcriptions", response_model=List[schemas.TranscriptionHistory])
async def get_user_transcriptions(
    skip: int = 0,
    limit: int = 50,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obtener el historial de transcripciones del usuario"""
    user = db.query(models.User).filter(models.User.username == current_user["sub"]).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    transcriptions = db.query(models.Transcription)\
        .filter(models.Transcription.user_id == user.id)\
        .order_by(models.Transcription.created_at.desc())\
        .offset(skip)\
        .limit(limit)\
        .all()
    
    return transcriptions


@router.delete("/transcriptions/{transcription_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_transcription(
    transcription_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Eliminar una transcripción del historial"""
    user = db.query(models.User).filter(models.User.username == current_user["sub"]).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    transcription = db.query(models.Transcription).filter(
        models.Transcription.id == transcription_id,
        models.Transcription.user_id == user.id
    ).first()
    
    if not transcription:
        raise HTTPException(status_code=404, detail="Transcription not found")
    
    db.delete(transcription)
    db.commit()
    
    return None
