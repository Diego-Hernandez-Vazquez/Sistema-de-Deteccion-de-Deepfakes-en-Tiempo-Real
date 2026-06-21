"""
Detector Avanzado de Deepfakes
Este script incluye múltiples métodos para detectar imágenes falsas
"""

from transformers import pipeline
import os
from PIL import Image, ImageFilter, ImageEnhance
import numpy as np

def analyze_image_properties(image_path):
    """Analiza propiedades técnicas de la imagen que podrían indicar manipulación"""
    try:
        with Image.open(image_path) as img:
            print(f"\n📊 PROPIEDADES TÉCNICAS:")
            print("-" * 30)
            print(f"   📏 Dimensiones: {img.size[0]}x{img.size[1]}")
            print(f"   🎨 Modo de color: {img.mode}")
            print(f"   📁 Formato: {img.format}")
            
            # Verificar metadatos EXIF
            if hasattr(img, '_getexif'):
                exif = img._getexif()
                if exif:
                    print(f"   📷 Metadatos EXIF: Presentes ({len(exif)} campos)")
                    # Buscar información de software de edición
                    software_tags = [0x0131, 0x0132]  # Software, DateTime
                    for tag in software_tags:
                        if tag in exif:
                            print(f"   ⚠️  Software detectado: {exif[tag]}")
                else:
                    print(f"   ⚠️  Metadatos EXIF: Ausentes (posible manipulación)")
            
            # Análisis de compresión
            if img.format == 'JPEG':
                # Las imágenes muy comprimidas o con artefactos pueden indicar manipulación
                img_array = np.array(img)
                if len(img_array.shape) == 3:
                    # Calcular varianza de color (imágenes sintéticas suelen tener patrones)
                    color_variance = np.var(img_array, axis=(0,1))
                    avg_variance = np.mean(color_variance)
                    print(f"   🎯 Varianza de color: {avg_variance:.2f}")
                    
                    if avg_variance < 100:
                        print(f"   🚨 ALERTA: Baja varianza de color (posible síntesis)")
                    elif avg_variance > 3000:
                        print(f"   ⚠️  ALERTA: Alta varianza de color (posible ruido artificial)")
            
    except Exception as e:
        print(f"   ❌ Error analizando propiedades: {e}")

# Las funciones test_different_models y advanced_analysis no se llaman desde main.py
# pero se mantienen aquí para el uso del script avanzado como independiente.

def test_different_models():
    """Prueba varios modelos especializados en detección de deepfakes"""
    
    # Lista extendida de modelos para probar
    specialized_models = [
        # Modelos específicos de deepfakes
        ("dima806/deepfake_vs_real_image_detection", "Deepfake Detector v1"),
        ("rizvandwiki/gender-classification-2", "Clasificador de género (puede detectar anomalías)"),
        
        # Modelos de detección de imágenes AI
        ("umm-maybe/AI-image-detector", "AI Image Detector"),
        ("Organika/sdxl-detector", "Stable Diffusion Detector"),
        
        # Modelos generales que pueden ayudar
        ("microsoft/DiT-base", "Document Image Transformer"),
        ("google/vit-base-patch16-224", "Vision Transformer Base"),
    ]
    
    working_models = []
    
    print("🔄 Probando modelos especializados...")
    
    for model_id, display_name in specialized_models:
        try:
            print(f"  📦 Probando {display_name}...")
            classifier = pipeline("image-classification", model=model_id)
            working_models.append((classifier, display_name, model_id))
            print(f"  ✅ {display_name} - OK")
        except Exception as e:
            print(f"  ❌ {display_name} - Error: {str(e)[:60]}...")
            continue
    
    return working_models

def advanced_analysis(image_path):
    """Realiza un análisis avanzado combinando múltiples técnicas"""
    
    if not os.path.exists(image_path):
        print(f"❌ Imagen '{image_path}' no encontrada")
        return
    
    print(f"\n🔍 ANÁLISIS AVANZADO DE DEEPFAKES")
    print("=" * 60)
    print(f"📁 Archivo: {image_path}")
    
    # 1. Análisis de propiedades técnicas
    analyze_image_properties(image_path)
    
    # 2. Cargar y probar múltiples modelos
    models = test_different_models()
    
    if not models:
        print("\n❌ No hay modelos disponibles para análisis")
        return
    
    print(f"\n🤖 ANÁLISIS CON {len(models)} MODELOS:")
    print("=" * 50)
    
    fake_votes = 0
    real_votes = 0
    detailed_results = []
    
    for i, (classifier, model_name, model_id) in enumerate(models, 1):
        try:
            print(f"\n🔬 Modelo {i}: {model_name}")
            print("-" * 40)
            
            result = classifier(image_path)
            
            # Analizar resultados
            fake_score = 0
            real_score = 0
            
            for pred in result:
                label_lower = pred['label'].lower()
                score = pred['score']
                print(f"   📊 {pred['label']}: {score*100:.2f}%")
                
                # Clasificar como fake o real basado en las etiquetas
                fake_keywords = ['fake', 'artificial', 'generated', 'synthetic', 'deepfake', 'ai', 'computer']
                real_keywords = ['real', 'authentic', 'human', 'natural', 'genuine', 'actual']
                
                if any(keyword in label_lower for keyword in fake_keywords):
                    fake_score = max(fake_score, score)
                elif any(keyword in label_lower for keyword in real_keywords):
                    real_score = max(real_score, score)
            
            # Votar
            if fake_score > real_score:
                fake_votes += 1
                verdict = "🔴 FAKE"
            elif real_score > fake_score:
                real_votes += 1
                verdict = "🟢 REAL"
            else:
                # Si no hay clasificación clara, usar la predicción más alta
                best_pred = max(result, key=lambda x: x['score'])
                if best_pred['score'] > 0.7:
                    verdict = "🤔 INCIERTO (alta confianza en categoría desconocida)"
                else:
                    verdict = "🤔 INCIERTO (baja confianza)"
            
            print(f"   🎯 Veredicto del modelo: {verdict}")
            detailed_results.append((model_name, verdict, fake_score, real_score))
            
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    # Resultado final
    print(f"\n🏆 VEREDICTO FINAL:")
    print("=" * 40)
    print(f"🔴 Votos FAKE: {fake_votes}")
    print(f"🟢 Votos REAL: {real_votes}")
    
    if fake_votes > real_votes:
        confidence = (fake_votes / (fake_votes + real_votes)) * 100
        print(f"\n🚨 RESULTADO: DEEPFAKE DETECTADO")
        print(f"   Confianza: {confidence:.1f}%")
        
        if confidence >= 75:
            print(f"   🔥 ALERTA ALTA: Múltiples modelos concuerdan")
        elif confidence >= 60:
            print(f"   ⚠️  ALERTA MEDIA: Mayoría de modelos concuerdan")
        else:
            print(f"   💡 ALERTA BAJA: Revisar manualmente")
            
    elif real_votes > fake_votes:
        confidence = (real_votes / (fake_votes + real_votes)) * 100
        print(f"\n✅ RESULTADO: IMAGEN REAL")
        print(f"   Confianza: {confidence:.1f}%")
    else:
        print(f"\n🤔 RESULTADO: EMPATE - REVISAR MANUALMENTE")
    
    # Recomendaciones
    print(f"\n💡 RECOMENDACIONES ADICIONALES:")
    print("   • Examina manualmente bordes de la cara y cabello")
    print("   • Busca inconsistencias en iluminación y sombras")
    print("   • Revisa si hay artefactos en los ojos y dientes")
    print("   • Verifica que las texturas se vean naturales")
    
    if fake_votes > 0:
        print("   • ⚠️  PRECAUCIÓN: Al menos un modelo detectó posible manipulación")

if __name__ == "__main__":
    image_path = "cristiano.jpg"
    advanced_analysis(image_path)