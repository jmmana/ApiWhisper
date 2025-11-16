# Whisper Transcription API

API REST para transcripción de audio a texto usando [OpenAI Whisper](https://github.com/openai/whisper) con autenticación JWT.

## 📋 Características

- **Autenticación JWT**: endpoints protegidos con tokens Bearer
- **Transcripción de audio**: soporte para múltiples formatos (mp3, wav, m4a, etc.)
- **Múltiples modelos Whisper**: desde `tiny` hasta `large` según necesidades
- **Soporte multiidioma**: detección automática o especificación manual
- **API REST**: FastAPI con documentación automática (Swagger/OpenAPI)
- **Dockerizado**: despliegue fácil con Docker Compose

---

## 🚀 Inicio Rápido

### Prerequisitos

- Python 3.9+ (para desarrollo local) o Docker + Docker Compose
- FFmpeg (instalado automáticamente en Docker)

### Instalación Local

1. Clonar el repositorio:
```bash
git clone <repo-url>
cd ApiWhisper
```

2. Crear entorno virtual e instalar dependencias:
```bash
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
pip install -r requirements.txt
```

3. Configurar variables de entorno (copiar `.env` de ejemplo):
```bash
cp .env.example .env
# Editar .env con tus valores (ver sección Configuración)
```

4. Ejecutar el servidor:
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Instalación con Docker (Recomendado)

```bash
docker-compose up --build
```

La API estará disponible en `http://localhost:8000`

---

## ⚙️ Configuración

Edita el archivo `.env` con las siguientes variables:

```env
# Aplicación
APP_NAME=whisper-api
APP_ENV=development
APP_PORT=8000

# JWT (¡CAMBIA JWT_SECRET EN PRODUCCIÓN!)
JWT_SECRET=super_secret_key_cambiala_en_prod
JWT_ALGORITHM=HS256
JWT_EXPIRES_MINUTES=60

# Credenciales de demostración
DEMO_USERNAME=admin
DEMO_PASSWORD=super-secret

# Whisper
WHISPER_MODEL_NAME=small
MAX_AUDIO_SIZE_MB=25
```

### Variables Importantes

| Variable | Descripción | Valores |
|----------|-------------|---------|
| `JWT_SECRET` | Clave secreta para firmar tokens | Cadena alfanumérica larga (mínimo 32 caracteres en producción) |
| `JWT_EXPIRES_MINUTES` | Tiempo de expiración del token | Número entero (60 = 1 hora) |
| `WHISPER_MODEL_NAME` | Modelo por defecto si no se especifica | `tiny`, `base`, `small`, `medium`, `large` |
| `MAX_AUDIO_SIZE_MB` | Límite de tamaño de archivo | Número entero (1-1024) |

---

## 🎯 Modelos Whisper

La API soporta 5 modelos de Whisper. **La elección del modelo es crítica** para el balance entre velocidad, precisión y recursos.

| Modelo | Parámetros | Tamaño | RAM requerida | Velocidad (CPU) | Precisión | Caso de uso |
|--------|------------|---------|---------------|-----------------|-----------|-------------|
| `tiny` | 39M | ~75 MB | ~1 GB | Muy rápida | Básica | Pruebas rápidas, transcripciones simples |
| `base` | 74M | ~142 MB | ~1 GB | Rápida | Aceptable | Desarrollo, demos |
| `small` | 244M | ~466 MB | ~2 GB | Moderada | Buena | **Recomendado para producción CPU** |
| `medium` | 769M | ~1.5 GB | ~5 GB | Lenta | Muy buena | Producción con GPU, alta precisión |
| `large` | 1550M | ~2.9 GB | ~10 GB | Muy lenta | Excelente | Máxima calidad, requiere GPU potente |

### Recomendaciones de Uso

#### Para Desarrollo y Pruebas
- **`tiny` o `base`**: arranque rápido, ideal para validar funcionalidad
- Carga en segundos, transcribe archivos cortos en tiempo real

#### Para Producción (CPU)
- **`small`**: mejor balance calidad/velocidad sin GPU
- Transcripción precisa en español/inglés en ~30-60 segundos por minuto de audio

#### Para Producción (GPU)
- **`medium`**: precisión profesional con GPU de 8+ GB
- **`large`**: máxima calidad para transcripción médica, legal o académica
- Requiere CUDA y torch con soporte GPU

#### Consideraciones de Hardware

**CPU (sin GPU):**
```
tiny/base:   2-4 cores, 2 GB RAM
small:       4-8 cores, 4 GB RAM
medium:      NO recomendado (muy lento)
large:       NO recomendado (impracticable)
```

**GPU (con CUDA):**
```
small:       GTX 1060 (6GB) o superior
medium:      RTX 2060 (8GB) o superior
large:       RTX 3090 (24GB) o superior
```

### Cómo Especificar el Modelo

1. **Por defecto**: usa `WHISPER_MODEL_NAME` del `.env`
2. **Por request**: campo `model` en el form-data del POST

```bash
# Ejemplo: usar modelo tiny para prueba rápida
curl -X POST "http://localhost:8000/v1/transcribe" \
  -H "Authorization: Bearer <TOKEN>" \
  -F "file=@audio.mp3" \
  -F "model=tiny"
```

---

## 📡 Uso de la API

### 1. Autenticación (Obtener Token)

**Endpoint:** `POST /auth/login`

**Request:**
```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "super-secret"
  }'
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

### 2. Transcribir Audio

**Endpoint:** `POST /v1/transcribe`

**Headers:**
```
Authorization: Bearer <access_token>
```

**Body (multipart/form-data):**
- `file` (required): archivo de audio
- `language` (optional): código ISO 639-1 (ej. `es`, `en`, `fr`)
- `model` (optional): `tiny`, `base`, `small`, `medium`, `large`
- `task` (optional): `transcribe` (por defecto) o `translate`

**Request:**
```bash
curl -X POST "http://localhost:8000/v1/transcribe" \
  -H "Authorization: Bearer <TOKEN>" \
  -F "file=@audio.mp3" \
  -F "language=es" \
  -F "model=small" \
  -F "task=transcribe"
```

**Response:**
```json
{
  "text": "Hola, esto es una prueba de transcripción.",
  "language": "es",
  "duration": 3.2,
  "model_used": "small",
  "segments": [...],
  "tokens": 245,
  "processing_time": 2.8
}
```

### 3. Health Check

**Endpoint:** `GET /health`

```bash
curl http://localhost:8000/health
```

**Response:**
```json
{
  "status": "ok"
}
```

---

## 🧪 Probar con Postman

### Paso 1: Importar cURL (Login)

1. Abrir Postman → **Import** → **Raw text**
2. Pegar:
```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"super-secret"}'
```
3. **Continue** → **Import**

### Paso 2: Guardar Token Automáticamente

En la request importada, pestaña **Tests**, pegar:
```javascript
const json = pm.response.json();
pm.test("Status 200", () => pm.response.to.have.status(200));
pm.test("Has access_token", () => pm.expect(json).to.have.property("access_token"));
if (json && json.access_token) {
  pm.collectionVariables.set("token", json.access_token);
  console.log("Token guardado:", json.access_token);
}
```

### Paso 3: Request de Transcripción

1. Crear nueva request: `POST http://localhost:8000/v1/transcribe`
2. **Authorization** → Type: **Bearer Token** → Token: `{{token}}`
3. **Body** → **form-data**:
   - Key: `file` (type: File) → seleccionar audio
   - Key: `model` (type: Text) → `small`
   - Key: `language` (type: Text) → `es`
4. **Send**

---

## 📁 Estructura del Proyecto

```
ApiWhisper/
├── main.py                 # Punto de entrada FastAPI
├── routes_auth.py          # Endpoints de autenticación
├── routes_transcribe.py    # Endpoints de transcripción
├── requirements.txt        # Dependencias Python
├── Dockerfile              # Imagen Docker
├── docker-compose.yml      # Orquestación de contenedores
├── .env                    # Variables de entorno (no versionar)
└── README.md              # Este archivo
```

---

## 🔒 Seguridad

### Para Producción

1. **Cambiar `JWT_SECRET`**:
   - Generar una clave segura de al menos 32 caracteres
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

2. **Restringir CORS**:
   - Editar `main.py` → `allow_origins` con dominios específicos
   ```python
   allow_origins=["https://tudominio.com"]
   ```

3. **Credenciales**:
   - Reemplazar `DEMO_USERNAME` y `DEMO_PASSWORD` por sistema real de usuarios
   - Usar variables de entorno del sistema o secrets manager (AWS Secrets, Azure Key Vault)

4. **HTTPS**:
   - Desplegar detrás de proxy reverso (nginx/Caddy) con certificado SSL

5. **Rate Limiting**:
   - Implementar límites de requests por IP/usuario

---

## 🐳 Despliegue Docker

### Desarrollo
```bash
docker-compose up
```

### Producción
```bash
docker-compose -f docker-compose.yml up -d
```

### Variables de Entorno en Docker

El `docker-compose.yml` lee automáticamente el `.env`. Para producción:

1. Usar secretos de Docker:
```yaml
services:
  api:
    secrets:
      - jwt_secret
secrets:
  jwt_secret:
    external: true
```

2. O inyectar desde CI/CD (GitHub Actions, GitLab CI):
```yaml
env:
  JWT_SECRET: ${{ secrets.JWT_SECRET }}
```

---

## 📊 Logs y Monitoreo

### Ver logs en Docker
```bash
docker-compose logs -f api
```

### Logs locales
```bash
uvicorn main:app --log-level debug
```

### Métricas recomendadas
- Tiempo de transcripción por modelo
- Tasa de errores 4xx/5xx
- Uso de CPU/RAM por request
- Tokens JWT expirados/rechazados

---

## 🛠️ Troubleshooting

### Error: "Invalid or expired token"
- Verificar que el token no haya expirado (JWT_EXPIRES_MINUTES)
- Confirmar que `JWT_SECRET` es el mismo que generó el token
- En Postman, usar Authorization → Bearer Token → `{{token}}` (sin prefijo "Bearer ")

### Error: "Field required: file"
- Asegurar que el Body es `form-data` (no `raw` ni `binary`)
- El campo debe llamarse exactamente `file` y ser tipo File

### Error: ImportError soundfile/torch
- Instalar dependencias del sistema:
  ```bash
  # macOS
  brew install libsndfile ffmpeg
  
  # Ubuntu/Debian
  apt-get install libsndfile1 ffmpeg
  ```
- Para GPU, instalar torch con CUDA:
  ```bash
  pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
  ```

### Modelo tarda demasiado
- Reducir modelo: `tiny` o `base` para pruebas
- Usar GPU para `medium`/`large`
- Reducir longitud del audio (probar con clips de 10-30 segundos)

### Out of Memory
- Reducir `WHISPER_MODEL_NAME` a `tiny` o `base`
- Aumentar RAM disponible en Docker Desktop
- Limitar `MAX_AUDIO_SIZE_MB`

---

## 📚 Recursos Adicionales

- [Documentación Whisper](https://github.com/openai/whisper)
- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [JWT.io](https://jwt.io/) - Decodificar tokens
- [OpenAPI/Swagger UI](http://localhost:8000/docs) - Documentación interactiva (cuando el servidor corre)
- [ReDoc](http://localhost:8000/redoc) - Documentación alternativa

---

## 📄 Licencia

[Especificar licencia del proyecto]

---

## 🤝 Contribuir

1. Fork del repositorio
2. Crear rama de feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit de cambios (`git commit -am 'Añadir nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Crear Pull Request

---

## 📧 Soporte

Para reportar bugs o solicitar features, abrir un issue en [GitHub Issues](link-al-repo/issues).

---

**Desarrollado con ❤️ usando FastAPI y Whisper**