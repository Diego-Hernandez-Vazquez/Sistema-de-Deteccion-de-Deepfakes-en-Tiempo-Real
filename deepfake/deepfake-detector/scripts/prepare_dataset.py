# scripts/prepare_dataset.py

import os
import shutil
from pathlib import Path

def organize_your_dataset():
    """
    Si tus imágenes están mezcladas, este script te ayuda a organizarlas
    """
    # Suponiendo que tienes todas tus imágenes en una carpeta
    all_images_dir = "mis_imagenes"
    real_dir = "data/real_images"
    fake_dir = "data/fake_images"
    
    # Crear directorios
    os.makedirs(real_dir, exist_ok=True)
    os.makedirs(fake_dir, exist_ok=True)
    
    print("📁 Organizando dataset...")
    print("1. Coloca tus imágenes REALES en: data/real_images/")
    print("2. Coloca tus imágenes DEEPFAKE en: data/fake_images/")
    print(f"\nRecomendación: al menos 50 imágenes por carpeta")
    print(f"Formatos soportados: .jpg, .jpeg, .png")
    
    # Contar imágenes actuales
    real_count = len([f for f in os.listdir(real_dir) 
                     if f.lower().endswith(('.png', '.jpg', '.jpeg'))])
    fake_count = len([f for f in os.listdir(fake_dir) 
                     if f.lower().endswith(('.png', '.jpg', '.jpeg'))])
    
    print(f"\n📊 Imágenes actuales:")
    print(f"  Real: {real_count}")
    print(f"  Fake: {fake_count}")
    
    if real_count < 30 or fake_count < 30:
        print("\n⚠️  Necesitas más imágenes para un buen entrenamiento.")
        print("   Recomendado: 50+ reales y 50+ fakes")
    
    return real_dir, fake_dir

if __name__ == "__main__":
    organize_your_dataset()