from datetime import timedelta
from typing import List, Dict, Any
import json


def format_timestamp(seconds: float, format: str = "srt") -> str:
    """Formatea segundos a timestamp según el formato"""
    td = timedelta(seconds=seconds)
    hours = int(td.total_seconds() // 3600)
    minutes = int((td.total_seconds() % 3600) // 60)
    secs = int(td.total_seconds() % 60)
    millis = int((td.total_seconds() % 1) * 1000)
    
    if format == "srt":
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
    elif format == "vtt":
        return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millis:03d}"
    else:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millis:03d}"


def export_srt(segments: List[Dict[str, Any]]) -> str:
    """
    Exportar a formato SRT (SubRip)
    
    Formato:
    1
    00:00:00,000 --> 00:00:05,000
    Texto del primer segmento
    
    2
    00:00:05,000 --> 00:00:10,000
    Texto del segundo segmento
    """
    srt_lines = []
    
    for i, seg in enumerate(segments, 1):
        start = format_timestamp(seg["start"], "srt")
        end = format_timestamp(seg["end"], "srt")
        text = seg["text"].strip()
        
        # Añadir speaker si está disponible
        if "speaker" in seg and seg["speaker"]:
            text = f"[{seg['speaker']}] {text}"
        
        srt_lines.append(f"{i}")
        srt_lines.append(f"{start} --> {end}")
        srt_lines.append(text)
        srt_lines.append("")  # Línea en blanco
    
    return "\n".join(srt_lines)


def export_vtt(segments: List[Dict[str, Any]]) -> str:
    """
    Exportar a formato WebVTT
    
    Formato:
    WEBVTT
    
    00:00:00.000 --> 00:00:05.000
    Texto del primer segmento
    
    00:00:05.000 --> 00:00:10.000
    Texto del segundo segmento
    """
    vtt_lines = ["WEBVTT", ""]
    
    for seg in segments:
        start = format_timestamp(seg["start"], "vtt")
        end = format_timestamp(seg["end"], "vtt")
        text = seg["text"].strip()
        
        # Añadir speaker si está disponible
        if "speaker" in seg and seg["speaker"]:
            text = f"<v {seg['speaker']}>{text}"
        
        vtt_lines.append(f"{start} --> {end}")
        vtt_lines.append(text)
        vtt_lines.append("")  # Línea en blanco
    
    return "\n".join(vtt_lines)


def export_txt(segments: List[Dict[str, Any]], include_timestamps: bool = True) -> str:
    """
    Exportar a texto plano
    
    Con timestamps:
    [00:00:00] Texto del primer segmento
    [00:00:05] Texto del segundo segmento
    
    Sin timestamps:
    Texto del primer segmento
    Texto del segundo segmento
    """
    txt_lines = []
    
    for seg in segments:
        text = seg["text"].strip()
        
        if include_timestamps:
            timestamp = format_timestamp(seg["start"], "txt")
            line = f"[{timestamp}] "
        else:
            line = ""
        
        # Añadir speaker si está disponible
        if "speaker" in seg and seg["speaker"]:
            line += f"[{seg['speaker']}] "
        
        line += text
        txt_lines.append(line)
    
    return "\n".join(txt_lines)


def export_json_detailed(result: Dict[str, Any]) -> str:
    """
    Exportar a JSON detallado con toda la metadata
    
    Incluye:
    - Texto completo
    - Idioma detectado
    - Duración
    - Segmentos con timestamps
    - Word-level timestamps (si están disponibles)
    - Información de hablantes (si está disponible)
    """
    output = {
        "text": result.get("text", ""),
        "language": result.get("language"),
        "duration": result.get("duration"),
        "model_used": result.get("model_used"),
        "segments": result.get("segments", []),
        "processing_time": result.get("processing_time")
    }
    
    # Añadir información de hablantes si está disponible
    if "speakers" in result:
        output["speakers"] = result["speakers"]
        output["num_speakers"] = result.get("num_speakers", len(result["speakers"]))
    
    # Añadir word timestamps si están disponibles
    if result.get("segments"):
        word_timestamps = []
        for seg in result["segments"]:
            if "words" in seg:
                for w in seg["words"]:
                    word_timestamps.append({
                        "word": w["word"],
                        "start": w["start"],
                        "end": w["end"],
                        "speaker": seg.get("speaker")
                    })
        if word_timestamps:
            output["word_timestamps"] = word_timestamps
    
    return json.dumps(output, indent=2, ensure_ascii=False)


def export_transcript_by_speaker(segments: List[Dict[str, Any]]) -> str:
    """
    Exportar transcripción agrupada por hablante
    
    Formato:
    SPEAKER_00:
    Texto dicho por el primer hablante...
    Más texto del primer hablante...
    
    SPEAKER_01:
    Texto dicho por el segundo hablante...
    """
    if not segments or "speaker" not in segments[0]:
        return export_txt(segments, include_timestamps=False)
    
    lines = []
    current_speaker = None
    current_text = []
    
    for seg in segments:
        speaker = seg.get("speaker", "UNKNOWN")
        text = seg["text"].strip()
        
        if speaker != current_speaker:
            # Cambio de hablante
            if current_speaker is not None:
                lines.append(f"{current_speaker}:")
                lines.append(" ".join(current_text))
                lines.append("")
            
            current_speaker = speaker
            current_text = [text]
        else:
            current_text.append(text)
    
    # Añadir el último hablante
    if current_speaker is not None:
        lines.append(f"{current_speaker}:")
        lines.append(" ".join(current_text))
    
    return "\n".join(lines)


# Mapeo de formatos disponibles
EXPORT_FORMATS = {
    "srt": {
        "function": export_srt,
        "mime_type": "application/x-subrip",
        "extension": "srt",
        "description": "SubRip subtitle format"
    },
    "vtt": {
        "function": export_vtt,
        "mime_type": "text/vtt",
        "extension": "vtt",
        "description": "WebVTT subtitle format"
    },
    "txt": {
        "function": lambda segs: export_txt(segs, include_timestamps=True),
        "mime_type": "text/plain",
        "extension": "txt",
        "description": "Plain text with timestamps"
    },
    "txt-plain": {
        "function": lambda segs: export_txt(segs, include_timestamps=False),
        "mime_type": "text/plain",
        "extension": "txt",
        "description": "Plain text without timestamps"
    },
    "json": {
        "function": export_json_detailed,
        "mime_type": "application/json",
        "extension": "json",
        "description": "Detailed JSON with all metadata"
    },
    "speaker": {
        "function": export_transcript_by_speaker,
        "mime_type": "text/plain",
        "extension": "txt",
        "description": "Transcript grouped by speaker"
    }
}


def get_available_formats() -> List[str]:
    """Obtener lista de formatos disponibles"""
    return list(EXPORT_FORMATS.keys())


def export_transcription(result: Dict[str, Any], format: str) -> tuple[str, str, str]:
    """
    Exportar transcripción al formato especificado
    
    Args:
        result: Resultado de la transcripción (dict con text, segments, etc.)
        format: Formato de exportación (srt, vtt, txt, json, etc.)
    
    Returns:
        Tupla con (contenido, mime_type, extension)
    """
    if format not in EXPORT_FORMATS:
        raise ValueError(f"Unsupported format: {format}. Available: {get_available_formats()}")
    
    format_info = EXPORT_FORMATS[format]
    
    # Para JSON, pasar el resultado completo
    if format == "json":
        content = format_info["function"](result)
    else:
        # Para otros formatos, pasar solo los segmentos
        segments = result.get("segments", [])
        content = format_info["function"](segments)
    
    return content, format_info["mime_type"], format_info["extension"]
