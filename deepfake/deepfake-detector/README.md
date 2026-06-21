# Deepfake Detector API (Backend Engine)

**Arquitectura:** API RESTful (FastAPI)  
**Motor de IA:** Vision Transformer (ViT) Feature Extraction + Scikit-Learn Ensemble Model  
**Estado:** Producción Local / Investigación

---

## Descripción del Proyecto
Este repositorio contiene el núcleo lógico (Backend) del Sistema de Detección de Deepfakes. En lugar de depender exclusivamente de modelos monolíticos pesados, esta arquitectura implementa un enfoque híbrido: utiliza un modelo pre-entrenado de *Hugging Face* (`google/vit-base-patch16-224`) únicamente como extractor de características visuales (*embeddings*), y delega la clasificación final a un modelo *Ensemble* personalizado y ligero entrenado en Scikit-Learn.

Esta estrategia garantiza inferencias de baja latencia (listas para operar en tiempo real) y permite la ejecución en CPU sin requerir hardware dedicado (GPUs).

---

## Stack Tecnológico
* **Framework Web:** FastAPI (con servidor ASGI Uvicorn).
* **Machine Learning:** PyTorch, Scikit-Learn, Transformers (Hugging Face).
* **Procesamiento de Imágenes:** Pillow (PIL), NumPy.

---

## Guía de Instalación y Despliegue

### 1. Preparación del Entorno
Se recomienda encarecidamente utilizar **Python 3.11 o 3.12** para garantizar la compatibilidad de los binarios compilados de C++ que utilizan las librerías de Inteligencia Artificial.

```powershell
# 1. Crear entorno virtual
python -m venv venv

# 2. Activar entorno virtual (Windows)
.\venv\Scripts\Activate.ps1

# 3. Instalar dependencias base y motor de PyTorch
pip install -r requirements.txt
pip install scikit-learn torch torchvision
```

### 2. Aprovisionamiento del Modelo
El servidor requiere el modelo clasificador en la ruta /models. Si no cuentas con el archivo custom_ensemble.pkl, puedes generarlo ejecutando el pipeline de entrenamiento local:

```bash
python scripts/train_custom.py
```

### 3. Levantamiento del Servidor
Inicia el servidor backend utilizando Uvicorn con recarga en caliente para desarrollo:

```bash
uvicorn api_server:app --reload
```

El servidor estará a la escucha en: http://127.0.0.1:8000

## Documentación de la API (Endpoints Principales)
FastAPI genera automáticamente documentación interactiva (Swagger UI). Una vez que el servidor esté corriendo, puedes explorar y probar los endpoints gráficamente accediendo a:

http://127.0.0.1:8000/docs

| Método | Endpoint | Descripción |
| :--- | :--- | :--- |
| `GET` | `/` | Retorna el estado general de la API y la versión actual. |
| `GET` | `/health` | Verificación de salud del sistema y validación de carga del archivo `.pkl`. |
| `GET` | `/model/status` | Retorna metadatos técnicos del modelo cargado en memoria. |
| `POST` | `/api/detectar-deepfake/` | **Core Endpoint:** Recibe un `UploadFile`, ejecuta el análisis forense, extrae tensores y retorna el *score* de probabilidad. |
| `POST` | `/api/entrenar-modelo/` | Dispara una tarea en segundo plano (*Background Task*) para reentrenar el modelo con nuevas imágenes locales. |

## Troubleshooting y Notas de Ingeniería

* **CORS (Cross-Origin Resource Sharing):** La API está configurada por defecto para aceptar tráfico desde `localhost:5173` y `localhost:3000` para integrarse limpiamente con clientes frontend modernos (Vite/React).
* **Bloqueos de DLL en Windows:** Si al levantar Uvicorn te enfrentas a un error del tipo *`DLL load failed while importing _ansari_swilk_statistics`* o *`_stats_pythran`*, esto ocurre por las políticas de Control de Aplicaciones de Windows 11. Asegúrate de **NO** estar utilizando la versión de Python de la Microsoft Store. Utiliza una versión nativa instalada desde `python.org` con los permisos adecuados.
* **Extracción Fallida por PyTorch:** Si la consola arroja `PyTorch was not found`, el sistema capturará el error pero devolverá tensores vacíos (ceros), lo que resultará en un falso veredicto "Incierto". Es imperativo validar que el motor base de tensores (`torch`) esté correctamente aprovisionado en el entorno.