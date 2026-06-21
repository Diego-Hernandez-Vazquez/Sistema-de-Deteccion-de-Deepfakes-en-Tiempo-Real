# scripts/enhance_dataset.py

import os
import shutil
from pathlib import Path
import requests
from PIL import Image
import hashlib
import cv2
import numpy as np

class DatasetEnhancer:
    """Herramientas para mejorar tu dataset de entrenamiento"""
    
    @staticmethod
    def validate_images(directory: str):
        """Valida y limpia imágenes corruptas"""
        valid_count = 0
        corrupted = []
        
        for img_file in os.listdir(directory):
            img_path = os.path.join(directory, img_file)
            
            try:
                with Image.open(img_path) as img:
                    img.verify()  # Verificar integridad
                valid_count += 1
            except:
                corrupted.append(img_file)
                os.remove(img_path)
                print(f"❌ Eliminada imagen corrupta: {img_file}")
        
        print(f"✅ {valid_count} imágenes válidas, {len(corrupted)} eliminadas")
        return valid_count
    
    @staticmethod
    def augment_dataset(real_dir: str, fake_dir: str, augmentations_per_image=3):
        """Aumenta el dataset con transformaciones"""
        from albumentations import (
            Compose, HorizontalFlip, VerticalFlip, RandomRotate90,
            RandomBrightnessContrast, GaussianBlur, OpticalDistortion
        )
        
        # Definir aumentaciones
        transform = Compose([
            HorizontalFlip(p=0.5),
            VerticalFlip(p=0.2),
            RandomRotate90(p=0.3),
            RandomBrightnessContrast(p=0.5),
            GaussianBlur(blur_limit=3, p=0.2),
            OpticalDistortion(p=0.1),
        ])
        
        def augment_folder(folder_path: str):
            augmented_count = 0
            images = [f for f in os.listdir(folder_path) 
                     if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
            
            for img_file in images:
                img_path = os.path.join(folder_path, img_file)
                
                try:
                    # Leer imagen
                    image = cv2.imread(img_path)
                    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                    
                    # Aplicar aumentaciones
                    for i in range(augmentations_per_image):
                        augmented = transform(image=image)['image']
                        
                        # Guardar imagen aumentada
                        base_name = Path(img_file).stem
                        ext = Path(img_file).suffix
                        new_name = f"{base_name}_aug{i}{ext}"
                        new_path = os.path.join(folder_path, new_name)
                        
                        cv2.imwrite(new_path, cv2.cvtColor(augmented, cv2.COLOR_RGB2BGR))
                        augmented_count += 1
                        
                except Exception as e:
                    print(f"Error aumentando {img_file}: {e}")
            
            return augmented_count
        
        print("🔄 Aumentando dataset...")
        real_augmented = augment_folder(real_dir)
        fake_augmented = augment_folder(fake_dir)
        
        print(f"✅ Real: {real_augmented} aumentaciones")
        print(f"✅ Fake: {fake_augmented} aumentaciones")
        
        return real_augmented + fake_augmented
    
    @staticmethod
    def download_public_datasets(target_dir="data/external"):
        """Descarga datasets públicos para aumentar tu dataset"""
        datasets = {
            "Celeb-DF": "https://github.com/yuezunli/celeb-deepfakeforensics",
            "FaceForensics++": "http://kaldir.vc.in.tum.de/faceforensics_benchmark/",
            "DFDC": "https://ai.meta.com/datasets/dfdc/"
        }
        
        print("📥 Considera descargar datasets públicos:")
        for name, url in datasets.items():
            print(f"  • {name}: {url}")
        
        # Aquí puedes añadir código para descargar automáticamente
        # dependiendo de los términos de uso de cada dataset

# Uso:
if __name__ == "__main__":
    enhancer = DatasetEnhancer()
    
    # Validar imágenes
    enhancer.validate_images("data/real_images")
    enhancer.validate_images("data/fake_images")
    
    # Aumentar dataset (opcional)
    # enhancer.augment_dataset("data/real_images", "data/fake_images")