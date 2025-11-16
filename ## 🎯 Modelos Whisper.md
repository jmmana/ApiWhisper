## 🎯 Modelos Whisper

La API soporta 5 modelos de Whisper de OpenAI. **La elección del modelo es crítica** para el balance entre velocidad, precisión y recursos computacionales.

### Tabla Comparativa de Modelos

| Modelo | Parámetros | Tamaño del modelo | RAM necesaria | VRAM (GPU) | Velocidad relativa (CPU) | Precisión WER* | Caso de uso principal |
|--------|------------|-------------------|---------------|------------|--------------------------|----------------|----------------------|
| `tiny` | 39M | ~75 MB | ~1 GB | ~1 GB | 32x | ~5-8% | Prototipos, pruebas rápidas |
| `base` | 74M | ~142 MB | ~1 GB | ~1 GB | 16x | ~4-6% | Desarrollo, demos interactivas |
| `small` | 244M | ~466 MB | ~2 GB | ~2 GB | 6x | ~3-4% | **Producción CPU (recomendado)** |
| `medium` | 769M | ~1.5 GB | ~5 GB | ~5 GB | 2x | ~2-3% | Producción GPU, alta calidad |
| `large` | 1550M | ~2.9 GB | ~10 GB | ~10 GB | 1x (baseline) | ~1.5-2.5% | Máxima precisión, GPU potente |

*WER = Word Error Rate (Tasa de Error de Palabras) - menor es mejor. Datos aproximados en inglés.

---

### Descripción Detallada por Modelo

#### 🔷 `tiny` - El Explorador Rápido

**Características:**
- **39 millones** de parámetros
- Tamaño: **75 MB** (descarga/carga instantánea)
- Velocidad: **hasta 32x más rápido** que large en CPU
- Precisión: **básica** (~5-8% WER)

**Cuándo usar:**
- ✅ Prototipos y validación de concepto
- ✅ Transcripciones de audio limpio y claro
- ✅ Desarrollo local sin GPU
- ✅ Aplicaciones móviles o embebidas
- ✅ Cuando la velocidad es más importante que la precisión

**Cuándo NO usar:**
- ❌ Audio con ruido de fondo
- ❌ Acentos marcados o jergas
- ❌ Producción que requiere alta precisión
- ❌ Audio con múltiples hablantes

**Ejemplo de rendimiento:**
```
Audio de 1 minuto:
- CPU (i5/Ryzen 5): ~2-3 segundos
- GPU (RTX 3060): <1 segundo
```

**Casos de uso reales:**
- Transcripción de notas de voz personales
- Subtitulado de videos educativos simples
- Demos interactivas en conferencias
- Chatbots con respuesta por voz

---

#### 🔷 `base` - El Equilibrado Ligero

**Características:**
- **74 millones** de parámetros
- Tamaño: **142 MB**
- Velocidad: **hasta 16x más rápido** que large
- Precisión: **aceptable** (~4-6% WER)

**Cuándo usar:**
- ✅ Desarrollo y testing con mejor calidad que tiny
- ✅ Aplicaciones web con recursos limitados
- ✅ Transcripción de podcasts o entrevistas claras
- ✅ Entornos sin GPU donde tiny no es suficiente

**Mejoras sobre tiny:**
- Mejor manejo de acentos ligeros
- Más robusto ante ruido de fondo moderado
- Menos errores en nombres propios comunes
- Mejor puntuación automática

**Ejemplo de rendimiento:**
```
Audio de 1 minuto:
- CPU (i7/Ryzen 7): ~5-7 segundos
- GPU (RTX 3060): ~1-2 segundos
```

**Casos de uso reales:**
- MVP de productos SaaS
- Transcripción de llamadas de soporte
- Generación de actas de reuniones internas
- Aplicaciones educativas

---

#### 🔷 `small` - El Caballo de Batalla (⭐ Recomendado para CPU)

**Características:**
- **244 millones** de parámetros
- Tamaño: **466 MB**
- Velocidad: **6x más rápido** que large
- Precisión: **buena** (~3-4% WER)

**Por qué es el más recomendado:**
- ✅ **Mejor balance calidad/velocidad para producción CPU**
- ✅ Maneja múltiples idiomas con alta precisión
- ✅ Robusto ante ruido moderado y acentos diversos
- ✅ Funciona bien sin GPU en servidores modernos
- ✅ Tamaño razonable para deployment

**Cuándo usar:**
- ✅ **Producción en servidores sin GPU**
- ✅ Transcripción de entrevistas, podcasts profesionales
- ✅ Aplicaciones de subtitulado automático
- ✅ Sistemas de IVR (respuesta de voz interactiva)
- ✅ Transcripción médica/legal de nivel básico

**Mejoras sobre base:**
- Puntuación y capitalización más precisas
- Mejor detección de cambios de hablante
- Manejo superior de términos técnicos
- Menos errores en audio con música de fondo

**Ejemplo de rendimiento:**
```
Audio de 1 minuto (español):
- CPU (8 cores, 16GB RAM): ~30-45 segundos
- GPU (RTX 2060): ~3-5 segundos

Audio de 60 minutos:
- CPU: ~30-45 minutos
- GPU: ~3-5 minutos
```

**Casos de uso reales:**
- APIs de transcripción comerciales
- Plataformas de podcasts (Spotify, Apple Podcasts)
- Sistemas de transcripción en tiempo casi real
- Aplicaciones de accesibilidad (subtítulos para sordos)

---

#### 🔷 `medium` - El Profesional

**Características:**
- **769 millones** de parámetros
- Tamaño: **1.5 GB**
- Velocidad: **2x más rápido** que large
- Precisión: **muy buena** (~2-3% WER)

**Cuándo usar:**
- ✅ **Producción con GPU disponible** (8+ GB VRAM)
- ✅ Transcripción profesional (legal, médica, académica)
- ✅ Audio con múltiples hablantes
- ✅ Entornos ruidosos o grabaciones de baja calidad
- ✅ Idiomas menos comunes o dialectos

**Diferencias clave vs small:**
- **+50% de precisión** en nombres propios
- Mejor contexto semántico (menos errores de sentido)
- Manejo superior de jergas técnicas y acrónimos
- Puntuación casi perfecta en audio claro

**Requisitos mínimos:**
```
CPU (no recomendado): 16+ cores, 32GB RAM
GPU (recomendado): 
  - NVIDIA RTX 2060 (8GB) o superior
  - AMD Radeon RX 6800 (16GB)
  - Apple M1 Pro/Max (16GB unified)
```

**Ejemplo de rendimiento:**
```
Audio de 1 hora (inglés médico):
- CPU (16 cores): ~2-3 horas (no recomendado)
- GPU (RTX 3070): ~6-10 minutos
- GPU (RTX 4090): ~3-5 minutos
```

**Casos de uso reales:**
- Transcripción de juicios y deposiciones legales
- Historiales clínicos y consultas médicas
- Investigación académica (entrevistas cualitativas)
- Producción audiovisual profesional
- Transcripción forense

---

#### 🔷 `large` - El Titán de Precisión

**Características:**
- **1550 millones** de parámetros (1.55B)
- Tamaño: **2.9 GB**
- Velocidad: **baseline** (el más lento)
- Precisión: **excelente** (~1.5-2.5% WER)

**Cuándo usar:**
- ✅ **Máxima precisión requerida** (legal, médica, científica)
- ✅ Audio extremadamente desafiante (ruido, acentos fuertes)
- ✅ Transcripción de idiomas con pocos datos de entrenamiento
- ✅ Investigación académica donde cada palabra cuenta
- ✅ Post-producción sin restricciones de tiempo

**Nivel de precisión:**
- **Transcripción casi humana** en audio claro
- Reconocimiento superior de:
  - Nombres propios internacionales
  - Terminología médica/legal compleja
  - Dialectos y acentos regionales
  - Cambios de código (code-switching entre idiomas)

**Requisitos mínimos:**
```
CPU: NO PRÁCTICO (días de procesamiento)

GPU (obligatorio):
  - NVIDIA RTX 3090 (24GB) - mínimo recomendado
  - NVIDIA RTX 4090 (24GB) - óptimo
  - NVIDIA A100 (40GB/80GB) - producción enterprise
  - Apple M2 Ultra (64GB+) - alternativa macOS
```

**Ejemplo de rendimiento:**
```
Audio de 1 hora (multiidioma con ruido):
- GPU RTX 3090: ~15-25 minutos
- GPU RTX 4090: ~8-12 minutos
- GPU A100: ~5-8 minutos

Audio de 10 horas (dataset de investigación):
- GPU RTX 4090: ~2-3 horas
- Multiple A100s (paralelo): ~30-45 minutos
```

**Casos