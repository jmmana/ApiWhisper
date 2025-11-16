FROM python:3.11-slim

# Evitar prompts interactivos
ENV DEBIAN_FRONTEND=noninteractive

# Actualizar e instalar dependencias del sistema (ffmpeg es obligatorio para Whisper)
RUN apt-get update && \
    apt-get install -y --no-install-recommends ffmpeg git build-essential && \
    rm -rf /var/lib/apt/lists/*

# Crear directorio de trabajo
WORKDIR /app

# Copiar requirements primero (mejor cacheo de Docker)
COPY requirements.txt .

# Instalar dependencias de Python
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el código de la app
COPY main.py .
COPY routes_auth.py .
COPY routes_transcribe.py .

# Variables por defecto (puedes sobreescribir en docker-compose o en el entorno)
ENV APP_PORT=8000

# Exponer el puerto
EXPOSE 8000

# Comando por defecto para ejecutar FastAPI con Uvicorn
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
