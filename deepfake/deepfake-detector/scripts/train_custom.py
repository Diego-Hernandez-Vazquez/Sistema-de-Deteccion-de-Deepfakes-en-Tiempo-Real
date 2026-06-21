# scripts/train_custom.py

import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from transformers import AutoImageProcessor, AutoModelForImageClassification
from PIL import Image
import os
import numpy as np
from sklearn.metrics import accuracy_score, f1_score, classification_report
import joblib
from pathlib import Path
import logging
from datetime import datetime  # ¡AÑADE ESTA LÍNEA!

logger = logging.getLogger(__name__)

class CustomDeepfakeDetector:
    def __init__(self, real_dir: str, fake_dir: str):
        self.real_dir = real_dir
        self.fake_dir = fake_dir
        self.custom_ensemble = None
        self.feature_extractor = None
        self.scaler = None
        
    def count_images(self):
        """Cuenta las imágenes en cada directorio"""
        real_count = len([f for f in os.listdir(self.real_dir) 
                         if f.lower().endswith(('.png', '.jpg', '.jpeg'))])
        fake_count = len([f for f in os.listdir(self.fake_dir) 
                         if f.lower().endswith(('.png', '.jpg', '.jpeg'))])
        
        logger.info(f"📊 Imágenes reales: {real_count}, Imágenes fake: {fake_count}")
        return real_count, fake_count
    
    def create_custom_dataset(self):
        """Crea dataset balanceado de tus imágenes"""
        images = []
        labels = []
        
        # Cargar imágenes reales (label: 0)
        for img_file in os.listdir(self.real_dir):
            if img_file.lower().endswith(('.png', '.jpg', '.jpeg')):
                img_path = os.path.join(self.real_dir, img_file)
                images.append(img_path)
                labels.append(0)  # Real
        
        # Cargar imágenes deepfake (label: 1)
        for img_file in os.listdir(self.fake_dir):
            if img_file.lower().endswith(('.png', '.jpg', '.jpeg')):
                img_path = os.path.join(self.fake_dir, img_file)
                images.append(img_path)
                labels.append(1)  # Fake
        
        logger.info(f"📁 Dataset creado: {len(images)} imágenes totales")
        return images, labels
    
    def extract_features(self, image_paths, pretrained_model="google/vit-base-patch16-224"):
        """Extrae características usando modelos pre-entrenados"""
        from transformers import AutoImageProcessor, AutoModel
        import torch
        
        processor = AutoImageProcessor.from_pretrained(pretrained_model)
        model = AutoModel.from_pretrained(pretrained_model)
        model.eval()
        
        features = []
        processed = 0
        
        for img_path in image_paths:
            try:
                image = Image.open(img_path).convert('RGB')
                
                # Redimensionar si es muy grande
                max_size = 512
                if max(image.size) > max_size:
                    image.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
                
                inputs = processor(images=image, return_tensors="pt")
                
                with torch.no_grad():
                    outputs = model(**inputs)
                    # Usar el embedding del token [CLS]
                    cls_embedding = outputs.last_hidden_state[:, 0, :].numpy()
                    features.append(cls_embedding.flatten())
                
                processed += 1
                if processed % 10 == 0:
                    logger.info(f"  🔍 Procesadas {processed}/{len(image_paths)} imágenes...")
                    
            except Exception as e:
                logger.error(f"Error procesando {img_path}: {e}")
                # Usar vector de características promedio como fallback
                if len(features) > 0:
                    features.append(np.mean(features, axis=0))
                else:
                    features.append(np.zeros(768))  # Dimensión para ViT-base
        
        logger.info(f"✅ Extracción de características completada: {len(features)} vectores")
        return np.array(features)
    
    def train_ensemble_classifier(self):
        """Entrena un ensemble personalizado con tus datos"""
        from sklearn.ensemble import RandomForestClassifier, VotingClassifier
        from sklearn.svm import SVC
        from sklearn.preprocessing import StandardScaler
        from sklearn.model_selection import train_test_split
        from sklearn.metrics import confusion_matrix
        
        logger.info("🎯 Iniciando entrenamiento del ensemble personalizado...")
        
        # Contar imágenes
        real_count, fake_count = self.count_images()
        
        if real_count < 20 or fake_count < 20:
            logger.warning(f"⚠️  Dataset pequeño (real: {real_count}, fake: {fake_count}). "
                          "Precisión podría ser limitada.")
        
        # Crear dataset
        image_paths, labels = self.create_custom_dataset()
        
        if len(image_paths) < 40:
            logger.error(f"❌ Dataset muy pequeño ({len(image_paths)} imágenes). "
                        "Se necesitan al menos 40 imágenes para entrenar.")
            return 0.0, 0.0
        
        logger.info("🔍 Extrayendo características...")
        features = self.extract_features(image_paths)
        
        # Normalizar características
        self.scaler = StandardScaler()
        features_scaled = self.scaler.fit_transform(features)
        
        # Dividir dataset (80% train, 20% test)
        X_train, X_test, y_train, y_test = train_test_split(
            features_scaled, labels, 
            test_size=0.2, 
            random_state=42, 
            stratify=labels
        )
        
        logger.info(f"📊 Conjuntos: Train={len(X_train)}, Test={len(X_test)}")
        
        logger.info("🤖 Entrenando ensemble de clasificadores...")
        
        # Crear ensemble de clasificadores
        rf = RandomForestClassifier(
            n_estimators=100,
            max_depth=15,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            class_weight='balanced',
            n_jobs=-1  # Usar todos los cores
        )
        
        svm = SVC(
            probability=True,
            kernel='rbf',
            C=1.0,
            gamma='scale',
            class_weight='balanced',
            random_state=42
        )
        
        self.custom_ensemble = VotingClassifier(
            estimators=[('rf', rf), ('svm', svm)],
            voting='soft',
            weights=[2, 1]
        )
        
        # Entrenar
        self.custom_ensemble.fit(X_train, y_train)
        
        # Evaluación
        y_pred = self.custom_ensemble.predict(X_test)
        y_pred_proba = self.custom_ensemble.predict_proba(X_test)[:, 1]
        
        accuracy = accuracy_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred)
        
        # Reporte detallado
        report = classification_report(y_test, y_pred, 
                                     target_names=['Real', 'Fake'],
                                     output_dict=True)
        
        # Matriz de confusión
        cm = confusion_matrix(y_test, y_pred)
        
        logger.info("=" * 50)
        logger.info("📈 RESULTADOS DEL ENTRENAMIENTO")
        logger.info("=" * 50)
        logger.info(f"✅ Accuracy: {accuracy:.2%}")
        logger.info(f"✅ F1-Score: {f1:.2%}")
        logger.info(f"✅ Precisión Real: {report['Real']['precision']:.2%}")
        logger.info(f"✅ Precisión Fake: {report['Fake']['precision']:.2%}")
        logger.info(f"✅ Recall Real: {report['Real']['recall']:.2%}")
        logger.info(f"✅ Recall Fake: {report['Fake']['recall']:.2%}")
        logger.info(f"📊 Matriz de confusión:\n{cm}")
        logger.info("=" * 50)
        
        # Mostrar algunas predicciones de ejemplo
        logger.info("🔍 Ejemplos de predicciones:")
        for i in range(min(5, len(X_test))):
            true_label = "Real" if y_test[i] == 0 else "Fake"
            pred_label = "Real" if y_pred[i] == 0 else "Fake"
            confidence = max(y_pred_proba[i], 1 - y_pred_proba[i]) * 100
            logger.info(f"  Ejemplo {i+1}: Verdadero={true_label}, "
                       f"Predicción={pred_label}, Confianza={confidence:.1f}%")
        
        return accuracy, f1
    
    def save_model(self, path="models/custom_ensemble.pkl"):
        """Guarda el modelo entrenado"""
        os.makedirs(os.path.dirname(path), exist_ok=True)
        
        save_data = {
            'ensemble': self.custom_ensemble,
            'scaler': self.scaler,
            'real_dir': self.real_dir,
            'fake_dir': self.fake_dir,
            'timestamp': str(datetime.now())
        }
        
        joblib.dump(save_data, path)
        logger.info(f"💾 Modelo guardado en {path}")
        
        # También guardar información del modelo
        info_path = path.replace('.pkl', '_info.txt')
        with open(info_path, 'w') as f:
            f.write(f"Modelo entrenado: {datetime.now()}\n")
            f.write(f"Directorio real: {self.real_dir}\n")
            f.write(f"Directorio fake: {self.fake_dir}\n")
        
        return path
    
    def load_model(self, path="models/custom_ensemble.pkl"):
        """Carga el modelo entrenado"""
        try:
            saved = joblib.load(path)
            self.custom_ensemble = saved['ensemble']
            self.scaler = saved['scaler']
            logger.info(f"📂 Modelo cargado desde {path}")
            return True
        except Exception as e:
            logger.error(f"❌ Error cargando modelo: {e}")
            return False

# Función para ejecutar desde línea de comandos
if __name__ == "__main__":
    import sys
    
    # Configurar logging
    logging.basicConfig(level=logging.INFO, 
                       format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
    # Directorios por defecto
    REAL_DIR = "data/real_images"
    FAKE_DIR = "data/fake_images"
    
    # Permitir especificar directorios como argumentos
    if len(sys.argv) > 2:
        REAL_DIR = sys.argv[1]
        FAKE_DIR = sys.argv[2]
    
    print("🎯 ENTRENAMIENTO DE MODELO PERSONALIZADO")
    print("=" * 50)
    
    if not os.path.exists(REAL_DIR):
        print(f"❌ Directorio de imágenes reales no encontrado: {REAL_DIR}")
        sys.exit(1)
    
    if not os.path.exists(FAKE_DIR):
        print(f"❌ Directorio de imágenes fake no encontrado: {FAKE_DIR}")
        sys.exit(1)
    
    try:
        # Crear y entrenar detector
        detector = CustomDeepfakeDetector(REAL_DIR, FAKE_DIR)
        accuracy, f1 = detector.train_ensemble_classifier()
        
        # Guardar modelo
        detector.save_model()
        
        print(f"\n✅ Entrenamiento completado exitosamente!")
        print(f"📊 Accuracy final: {accuracy:.2%}")
        print(f"📊 F1-Score: {f1:.2%}")
        print(f"💾 Modelo guardado en: models/custom_ensemble.pkl")
        
    except Exception as e:
        print(f"❌ Error durante el entrenamiento: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)