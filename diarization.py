from typing import List, Dict, Any
import os

# Intentar importar pyannote, pero hacerlo opcional
try:
    from pyannote.audio import Pipeline
    import torch
    DIARIZATION_AVAILABLE = True
except ImportError:
    DIARIZATION_AVAILABLE = False
    print("Warning: pyannote.audio not installed. Diarization features will be disabled.")
    print("To enable: pip install pyannote.audio torch")


class SpeakerDiarization:
    """Servicio para identificación de hablantes en audio"""
    
    def __init__(self):
        self.pipeline = None
        if DIARIZATION_AVAILABLE:
            hf_token = os.getenv("HUGGINGFACE_TOKEN")
            if hf_token:
                try:
                    self.pipeline = Pipeline.from_pretrained(
                        "pyannote/speaker-diarization-3.1",
                        use_auth_token=hf_token
                    )
                    # Mover a GPU si está disponible
                    if torch.cuda.is_available():
                        self.pipeline.to(torch.device("cuda"))
                    print("✓ Speaker diarization pipeline loaded successfully")
                except Exception as e:
                    print(f"✗ Failed to load diarization pipeline: {e}")
            else:
                print("Warning: HUGGINGFACE_TOKEN not set. Diarization disabled.")
                print("Get your token at: https://huggingface.co/settings/tokens")
    
    def is_available(self) -> bool:
        """Verificar si el servicio de diarización está disponible"""
        return self.pipeline is not None
    
    def add_speaker_labels(
        self, 
        segments: List[Dict[str, Any]], 
        audio_path: str,
        num_speakers: int = None,
        min_speakers: int = None,
        max_speakers: int = None
    ) -> tuple[List[Dict[str, Any]], List[str]]:
        """
        Añade etiquetas de hablante a los segmentos de transcripción
        
        Args:
            segments: Lista de segmentos de Whisper con start, end, text
            audio_path: Ruta al archivo de audio
            num_speakers: Número exacto de hablantes (opcional)
            min_speakers: Número mínimo de hablantes (opcional)
            max_speakers: Número máximo de hablantes (opcional)
        
        Returns:
            Tupla con (segmentos_con_hablantes, lista_de_hablantes_únicos)
        """
        if not self.is_available():
            raise RuntimeError(
                "Speaker diarization is not available. "
                "Install pyannote.audio and set HUGGINGFACE_TOKEN."
            )
        
        # Preparar parámetros de diarización
        diarization_params = {}
        if num_speakers:
            diarization_params["num_speakers"] = num_speakers
        if min_speakers:
            diarization_params["min_speakers"] = min_speakers
        if max_speakers:
            diarization_params["max_speakers"] = max_speakers
        
        # Ejecutar diarización
        print(f"Running speaker diarization on {audio_path}...")
        diarization = self.pipeline(audio_path, **diarization_params)
        
        # Mapear hablantes a segmentos
        segments_with_speakers = []
        speakers_set = set()
        
        for segment in segments:
            start = segment["start"]
            end = segment["end"]
            
            # Encontrar hablante dominante en este intervalo
            speaker = None
            max_overlap = 0
            
            for turn, _, speaker_label in diarization.itertracks(yield_label=True):
                # Calcular overlap entre el segmento de transcripción y el turno de habla
                overlap = min(end, turn.end) - max(start, turn.start)
                if overlap > max_overlap:
                    max_overlap = overlap
                    speaker = speaker_label
            
            # Añadir información del hablante al segmento
            segment_with_speaker = segment.copy()
            segment_with_speaker["speaker"] = speaker if speaker else "UNKNOWN"
            segments_with_speakers.append(segment_with_speaker)
            
            if speaker:
                speakers_set.add(speaker)
        
        # Ordenar lista de hablantes
        speakers_list = sorted(list(speakers_set))
        
        print(f"✓ Identified {len(speakers_list)} speakers: {speakers_list}")
        
        return segments_with_speakers, speakers_list


# Instancia global del servicio
diarization_service = SpeakerDiarization()
