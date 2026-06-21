from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import Dict, Any, Optional, List
import os
import shutil
from datetime import datetime
from PIL import Image
import asyncio
import logging
from dataclasses import dataclass, asdict
from enum import Enum
import joblib
import numpy as np
from pathlib import Path
import subprocess
import sys
import json

# Configuración de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuración
class ModelConfig:
    THRESHOLD_HIGH = 40.0
    THRESHOLD_MEDIUM = 20.0

class Verdict(Enum):
    REAL = "Real"
    DEEPFAKE = "Deepfake"
    UNCERTAIN = "Incierto"
    ERROR = "Error"

@dataclass
class AnalysisResult:
    """Resultado completo del análisis"""
    filename: str
    verdict: str
    is_deepfake: bool
    confidence_score: float
    fake_score: float
    real_score: float
    processing_time: float
    forensic_alerts: List[str]
    suggestions: List[str]
    
    def to_dict(self):
        # Convertir explícitamente todos los valores a tipos serializables
        result = {
            "filename": str(self.filename),
            "verdict": str(self.verdict),
            "is_deepfake": bool(self.is_deepfake),  # Asegurar que sea bool
            "confidence_score": float(self.confidence_score),
            "fake_score": float(self.fake_score),
            "real_score": float(self.real_score),
            "processing_time": float(self.processing_time),
            "forensic_alerts": [str(alert) for alert in self.forensic_alerts],
            "suggestions": [str(suggestion) for suggestion in self.suggestions]
        }
        return result

class CustomDeepfakeDetector:
    """Detector basado ÚNICAMENTE en tu modelo personalizado"""
    
    def __init__(self):
        self.custom_ensemble = None
        self.scaler = None
        self.feature_extractor = None
        self.model_loaded = False
        self.model_path = "models/custom_ensemble.pkl"
        
    def load_model(self):
        """Carga el modelo entrenado desde disco"""
        try:
            if os.path.exists(self.model_path):
                saved = joblib.load(self.model_path)
                self.custom_ensemble = saved['ensemble']
                self.scaler = saved['scaler']
                self.model_loaded = True
                logger.info(f"✅ Modelo personalizado cargado desde {self.model_path}")
                return True
            else:
                logger.warning(f"⚠️  Modelo personalizado no encontrado en {self.model_path}")
                logger.info("💡 Ejecuta: python scripts/train_custom.py")
                return False
        except Exception as e:
            logger.error(f"❌ Error cargando modelo personalizado: {e}")
            return False
    
    def _get_feature_extractor(self):
        """Obtiene el extractor de características (lazy loading)"""
        from transformers import AutoImageProcessor, AutoModel
        import torch
        
        if self.feature_extractor is None:
            try:
                processor = AutoImageProcessor.from_pretrained("google/vit-base-patch16-224")
                model = AutoModel.from_pretrained("google/vit-base-patch16-224")
                model.eval()
                self.feature_extractor = (processor, model)
            except Exception as e:
                logger.error(f"Error cargando extractor de características: {e}")
                raise
        
        return self.feature_extractor
    
    def extract_features(self, image_path):
        """Extrae características de una imagen usando ViT"""
        try:
            processor, model = self._get_feature_extractor()
            
            image = Image.open(image_path).convert('RGB')
            
            # Redimensionar si es muy grande (consistente con entrenamiento)
            max_size = 512
            if max(image.size) > max_size:
                image.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
            
            inputs = processor(images=image, return_tensors="pt")
            
            import torch
            with torch.no_grad():
                outputs = model(**inputs)
                # Usar el embedding del token [CLS]
                cls_embedding = outputs.last_hidden_state[:, 0, :].numpy()
                return cls_embedding.flatten()
        except Exception as e:
            logger.error(f"Error extrayendo características de {image_path}: {e}")
            # Retornar vector de ceros como fallback
            return np.zeros(768)
    
    def predict(self, image_path):
        """Predice usando ÚNICAMENTE el ensemble personalizado"""
        if not self.model_loaded or self.custom_ensemble is None:
            raise ValueError("Modelo personalizado no cargado. Ejecuta el entrenamiento primero.")
        
        try:
            # Extraer características
            features = self.extract_features(image_path).reshape(1, -1)
            
            # Normalizar
            features_scaled = self.scaler.transform(features)
            
            # Predecir
            prediction = self.custom_ensemble.predict_proba(features_scaled)[0]
            
            fake_score = float(prediction[1] * 100)
            real_score = float(prediction[0] * 100)
            confidence = abs(fake_score - real_score)
            is_deepfake = bool(prediction[1] > 0.5)  # Asegurar que sea bool
            
            return {
                'real_score': real_score,
                'fake_score': fake_score,
                'is_deepfake': is_deepfake,
                'confidence': confidence,
                'prediction_proba': [float(p) for p in prediction.tolist()]  # Convertir a float
            }
        except Exception as e:
            logger.error(f"Error en predicción: {e}")
            raise

class DeepfakeDetector:
    """Clase principal - SOLO usa modelo personalizado"""
    
    def __init__(self):
        self.detector = CustomDeepfakeDetector()
        self.model_loaded = False
        
    def initialize_model(self):
        """Inicializa el modelo personalizado"""
        logger.info("🔄 Inicializando detector de deepfake...")
        self.model_loaded = self.detector.load_model()
        
        if self.model_loaded:
            logger.info("✅ Modelo personalizado listo")
        else:
            logger.error("❌ No se pudo cargar el modelo personalizado")
        
        return self.model_loaded
    
    def perform_forensic_analysis(self, image_path: str) -> List[str]:
        """Realiza análisis forense básico de la imagen"""
        alerts = []
        
        try:
            with Image.open(image_path) as img:
                # Análisis de metadatos
                if hasattr(img, '_getexif'):
                    exif = img._getexif()
                    if not exif:
                        alerts.append("Sin metadatos EXIF")
                
                # Análisis básico de formato
                if image_path.lower().endswith('.jpg'):
                    alerts.append("Formato JPEG - compresión alta")
                
                # Tamaño y resolución
                width, height = img.size
                if width < 100 or height < 100:
                    alerts.append("Resolución muy baja")
                elif width > 2000 or height > 2000:
                    alerts.append("Resolución muy alta")
                    
        except Exception as e:
            logger.warning(f"Error en análisis forense: {str(e)}")
        
        return alerts
    
    def analyze_image(self, image_path: str, filename: str) -> AnalysisResult:
        """Analiza una imagen usando SOLO el modelo personalizado"""
        start_time = datetime.now()
        
        if not self.model_loaded:
            return AnalysisResult(
                filename=filename,
                verdict=Verdict.ERROR.value,
                is_deepfake=False,
                confidence_score=0.0,
                fake_score=0.0,
                real_score=0.0,
                processing_time=0.0,
                forensic_alerts=[],
                suggestions=["Modelo no cargado. Ejecuta el entrenamiento primero."]
            )
        
        # 1. Análisis forense
        forensic_alerts = []
        try:
            forensic_alerts = self.perform_forensic_analysis(image_path)
        except Exception as e:
            logger.warning(f"Error en análisis forense: {e}")
        
        # 2. Predicción con modelo personalizado
        try:
            prediction = self.detector.predict(image_path)
            
            fake_score = float(prediction['fake_score'])
            real_score = float(prediction['real_score'])
            confidence = float(prediction['confidence'])
            is_deepfake = bool(prediction['is_deepfake'])  # Asegurar que sea bool
            
            # 3. Determinar veredicto basado en confianza
            suggestions = []
            if confidence >= ModelConfig.THRESHOLD_HIGH:
                verdict = Verdict.DEEPFAKE if is_deepfake else Verdict.REAL
                suggestions.append(f"Alta confianza ({confidence:.1f}%)")
            elif confidence >= ModelConfig.THRESHOLD_MEDIUM:
                verdict = Verdict.DEEPFAKE if is_deepfake else Verdict.REAL
                suggestions.append(f"Confianza moderada ({confidence:.1f}%)")
            else:
                verdict = Verdict.UNCERTAIN
                suggestions.append(f"Confianza baja ({confidence:.1f}%)")
            
            # 4. Considerar alertas forenses si es incierto
            if verdict == Verdict.UNCERTAIN and forensic_alerts:
                if len(forensic_alerts) >= 2:
                    verdict = Verdict.DEEPFAKE
                    is_deepfake = True
                    suggestions.append("Ajustado por alertas forenses")
            
            # 5. Información adicional
            if fake_score > 70:
                suggestions.append("Alta probabilidad de deepfake")
            elif real_score > 70:
                suggestions.append("Alta probabilidad de imagen real")
            
        except Exception as e:
            logger.error(f"Error en predicción: {e}")
            return AnalysisResult(
                filename=filename,
                verdict=Verdict.ERROR.value,
                is_deepfake=False,
                confidence_score=0.0,
                fake_score=0.0,
                real_score=0.0,
                processing_time=round((datetime.now() - start_time).total_seconds(), 2),
                forensic_alerts=forensic_alerts,
                suggestions=[f"Error en predicción: {str(e)}"]
            )
        
        processing_time = (datetime.now() - start_time).total_seconds()
        
        return AnalysisResult(
            filename=str(filename),
            verdict=str(verdict.value),
            is_deepfake=bool(is_deepfake),  # Asegurar que sea bool
            confidence_score=float(confidence),
            fake_score=float(fake_score),
            real_score=float(real_score),
            processing_time=float(processing_time),
            forensic_alerts=[str(alert) for alert in forensic_alerts],
            suggestions=[str(suggestion) for suggestion in suggestions]
        )

# Inicializar detector global
detector = DeepfakeDetector()

# Configurar FastAPI
app = FastAPI(
    title="Deepfake Detector API",
    description="API para detección de imágenes deepfake usando SOLO modelo personalizado",
    version="4.1.0"
)

# CORS
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    """Inicializa el modelo al arrancar"""
    await asyncio.to_thread(detector.initialize_model)

@app.get("/")
async def read_root():
    """Endpoint de salud"""
    model_status = "loaded" if detector.model_loaded else "not_loaded"
    model_path = detector.detector.model_path
    
    return {
        "status": "ok",
        "message": "Deepfake Detector API v4.1 en funcionamiento",
        "version": "4.1.0",
        "model_status": model_status,
        "model_path": model_path,
        "strategy": "ÚNICAMENTE modelo personalizado",
        "note": "Si el modelo no está cargado, ejecuta: python scripts/train_custom.py"
    }

@app.get("/health")
async def health_check():
    """Endpoint de verificación de salud"""
    return {
        "status": "healthy" if detector.model_loaded else "unhealthy",
        "model_loaded": bool(detector.model_loaded),  # Asegurar que sea bool
        "model_path": str(detector.detector.model_path),
        "model_exists": bool(os.path.exists(detector.detector.model_path)),
        "timestamp": str(datetime.now().isoformat())
    }

@app.get("/model/status")
async def model_status():
    """Estado detallado del modelo"""
    model_path = detector.detector.model_path
    model_exists = os.path.exists(model_path)
    
    info = {
        "model_loaded": bool(detector.model_loaded),
        "model_path": str(model_path),
        "model_exists": bool(model_exists),
    }
    
    if model_exists:
        try:
            info["model_file_size"] = int(os.path.getsize(model_path))
            info["last_modified"] = str(datetime.fromtimestamp(os.path.getmtime(model_path)).isoformat())
            
            # Intentar cargar el modelo para más información
            saved = joblib.load(model_path)
            info["model_type"] = str(type(saved['ensemble']).__name__)
            info["has_scaler"] = bool(saved['scaler'] is not None)
            info["timestamp"] = str(saved.get('timestamp', 'desconocido'))
            info["model_valid"] = True
        except Exception as e:
            info["model_corrupted"] = True
            info["error"] = str(e)
    
    return info

@app.post("/api/detectar-deepfake/")
async def detectar_deepfake(file: UploadFile = File(...)):
    """
    Analiza una imagen para detectar si es un deepfake
    
    NOTA: Usa ÚNICAMENTE tu modelo personalizado entrenado con tus imágenes
    """
    # Validar tipo de archivo
    allowed_types = ["image/jpeg", "image/png", "image/webp", "image/jpg"]
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400, 
            detail=f"Tipo de archivo no soportado. Tipos permitidos: {', '.join(allowed_types)}"
        )
    
    # Crear archivo temporal
    temp_dir = "temp_uploads"
    os.makedirs(temp_dir, exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    safe_filename = "".join(c for c in file.filename if c.isalnum() or c in (' ', '.', '_', '-')).rstrip()
    temp_filename = os.path.join(temp_dir, f"temp_{timestamp}_{safe_filename}")
    
    try:
        # Guardar archivo temporalmente
        file_bytes = await file.read()
        
        # Validar tamaño (máximo 10MB)
        if len(file_bytes) > 10 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="Archivo demasiado grande (máximo 10MB)")
        
        with open(temp_filename, "wb") as buffer:
            buffer.write(file_bytes)
        
        # Analizar imagen
        result = detector.analyze_image(temp_filename, file.filename)
        
        # Formatear respuesta - asegurar que todo sea serializable
        response = {
            "success": True,
            "model_used": "custom_ensemble",
            "model_confidence": float(result.confidence_score),
            "analysis": result.to_dict()
        }
        
        # Depuración: imprimir la respuesta antes de enviarla
        logger.info(f"Respuesta preparada: {json.dumps(response, default=str)[:500]}...")
        
        return JSONResponse(content=response)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error procesando imagen: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500, 
            detail=f"Error interno del servidor: {str(e)}"
        )
    finally:
        # Limpiar archivo temporal
        if os.path.exists(temp_filename):
            try:
                os.remove(temp_filename)
                logger.debug(f"Archivo temporal eliminado: {temp_filename}")
            except Exception as e:
                logger.warning(f"No se pudo eliminar archivo temporal: {e}")

@app.post("/api/entrenar-modelo/")
async def entrenar_modelo(background_tasks: BackgroundTasks):
    """
    Entrena un nuevo modelo personalizado
    
    Requiere que tengas imágenes en:
    - data/real_images/ (imágenes reales)
    - data/fake_images/ (imágenes deepfake)
    """
    REAL_IMAGES_DIR = "data/real_images"
    FAKE_IMAGES_DIR = "data/fake_images"
    
    # Verificar directorios
    if not os.path.exists(REAL_IMAGES_DIR):
        raise HTTPException(
            status_code=400,
            detail=f"Directorio de imágenes reales no encontrado: {REAL_IMAGES_DIR}"
        )
    
    if not os.path.exists(FAKE_IMAGES_DIR):
        raise HTTPException(
            status_code=400,
            detail=f"Directorio de imágenes fake no encontrado: {FAKE_IMAGES_DIR}"
        )
    
    # Contar imágenes
    real_count = len([f for f in os.listdir(REAL_IMAGES_DIR) 
                     if f.lower().endswith(('.png', '.jpg', '.jpeg'))])
    fake_count = len([f for f in os.listdir(FAKE_IMAGES_DIR) 
                     if f.lower().endswith(('.png', '.jpg', '.jpeg'))])
    
    if real_count < 10 or fake_count < 10:
        raise HTTPException(
            status_code=400,
            detail=f"Dataset muy pequeño. Mínimo 10 imágenes por categoría. Actual: Real={real_count}, Fake={fake_count}"
        )
    
    # Ejecutar entrenamiento en background
    background_tasks.add_task(entrenar_modelo_background, REAL_IMAGES_DIR, FAKE_IMAGES_DIR)
    
    return {
        "success": True,
        "message": "Entrenamiento del modelo personalizado iniciado en background",
        "real_images": int(real_count),
        "fake_images": int(fake_count),
        "total_images": int(real_count + fake_count),
        "note": "El modelo se recargará automáticamente cuando termine el entrenamiento"
    }

def entrenar_modelo_background(real_dir: str, fake_dir: str):
    """Función para entrenar modelo en background"""
    try:
        logger.info("🎯 Iniciando entrenamiento del modelo personalizado...")
        
        # Ejecutar el script de entrenamiento
        cmd = [sys.executable, "scripts/train_custom.py", real_dir, fake_dir]
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=os.getcwd())
        
        if result.returncode == 0:
            logger.info("✅ Entrenamiento completado exitosamente")
            
            # Recargar modelo
            detector.model_loaded = detector.detector.load_model()
            
            if detector.model_loaded:
                logger.info("✅ Modelo personalizado recargado exitosamente")
            else:
                logger.error("❌ No se pudo recargar el modelo")
                
        else:
            logger.error(f"❌ Error en entrenamiento: {result.stderr}")
            
    except Exception as e:
        logger.error(f"❌ Error entrenando modelo personalizado: {e}")

@app.post("/api/reiniciar-modelo/")
async def reiniciar_modelo():
    """Reinicia el modelo (recarga desde disco)"""
    detector.model_loaded = detector.detector.load_model()
    
    return {
        "success": bool(detector.model_loaded),
        "message": "Modelo recargado" if detector.model_loaded else "Error recargando modelo",
        "model_loaded": bool(detector.model_loaded)
    }

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Manejador personalizado para excepciones HTTP"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": str(exc.detail),
            "status_code": int(exc.status_code)
        }
    )

# Manejador de errores genérico
@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    logger.error(f"Error no manejado: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": str(exc),
            "status_code": 500
        }
    )

if __name__ == "__main__":
    import uvicorn
    
    logger.info("🚀 Iniciando API de detección de Deepfakes v4.1...")
    logger.info("🎯✨ ESTRATEGIA: ÚNICAMENTE modelo personalizado")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=5000,
        reload=True,
        log_level="info"
    )