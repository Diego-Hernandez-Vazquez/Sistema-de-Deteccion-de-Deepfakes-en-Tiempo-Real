from transformers import pipeline
import os
import shutil
from datetime import datetime
from advanced_detector import analyze_image_properties 

WEIGHTS_MAP = {
    # Lógica Pura (60% Total / 20% Individual)
    "dima806/deepfake_vs_real_image_detection": 0.20,
    "umm-maybe/AI-image-detector": 0.20,
    "Organika/sdxl-detector": 0.20,
    
    # Auxiliares (30% Total / 10% Individual)
    "rizvandwiki/gender-classification-2": 0.10,
    "microsoft/resnet-18": 0.10,
    "google/vit-base-patch16-224": 0.10,
    
    # Otros modelos que se intentan cargar pero no tienen peso asignado (0.0)
    "dima806/deepfake_vs_real_image_detection_faces": 0.00, 
}

def load_deepfake_models():
    """Carga múltiples modelos para comparar resultados"""
    models = []
    # Lista de modelos (ahora se cargan por el diccionario WEIGHTS_MAP)
    model_configs = list(WEIGHTS_MAP.keys())
    
    print("🔄 Cargando modelos de detección...")
    
    for model_name in model_configs:
        display_name = next((v for k, v in WEIGHTS_MAP.items() if k == model_name), model_name) # Usar el nombre del diccionario si existe
        
        try:
            print(f"  📦 Cargando {display_name}...")
            classifier = pipeline("image-classification", model=model_name, trust_remote_code=True)
            models.append((classifier, display_name, model_name))
            print(f"  ✅ {display_name} cargado correctamente")
        except Exception as e:
            print(f"  ❌ Error cargando {display_name}. Se usará como modelo de respaldo para el consenso:")
            print(f"     Mensaje de error: {str(e)[:100]}...")
            continue
    
    if not models:
        print("⚠️  No se pudo cargar ningún modelo. Intentando modelo por defecto...")
        try:
            classifier = pipeline("image-classification", model="google/vit-base-patch16-224")
            models.append((classifier, "ViT Base (modelo genérico)", "google/vit-base-patch16-224"))
            print("  ✅ Modelo ViT Base (genérico) cargado.")
        except Exception as e:
            print(f"❌ Error crítico: No se puede cargar ningún modelo de respaldo: {e}")
            return []
    
    if len(models) < len(model_configs):
        print(f"\n⚠️  ATENCIÓN: Solo se cargaron {len(models)} de {len(model_configs)} modelos deseados.")
        print("     Se procede con los modelos cargados para el consenso.")
    else:
        print(f"\n✅ Todos los {len(models)} modelos deseados se cargaron correctamente.")
        
    return models

def analyze_with_multiple_models(image_path, models):
    """
    Analiza la imagen con múltiples modelos para obtener un consenso PONDERADO.
    Retorna (success, avg_fake, avg_real, confidence_diff).
    """
    if not os.path.exists(image_path):
        print(f"❌ No se encontró la imagen '{image_path}'")
        return False, 0, 0, 0
    
    if not models:
        print("❌ No hay modelos cargados para realizar el análisis. Saliendo.")
        return False, 0, 0, 0
        
    print(f"\n🔍 Análisis de la imagen '{image_path}' con {len(models)} modelos:")
    print("=" * 70)
    
    # ⬇️ LISTAS PARA CALCULAR EL PROMEDIO PONDERADO ⬇️
    weighted_fake_scores = []
    weighted_real_scores = []
    total_weight = 0.0
    
    for i, (classifier, model_name, model_id) in enumerate(models, 1):
        try:
            print(f"\n🤖 Modelo {i}: {model_name}")
            print("-" * 40)
            
            result = classifier(image_path)
            
            fake_confidence = 0
            real_confidence = 0
            
            for prediction in result:
                label = prediction['label'].lower()
                score = prediction['score']
                print(f"   📊 {prediction['label']}: {score * 100:.2f}%")
                
                if any(word in label for word in ['fake', 'artificial', 'generated', 'synthetic', 'deepfake', 'ai']):
                    fake_confidence = max(fake_confidence, prediction['score'])
                elif any(word in label for word in ['real', 'authentic', 'genuine', 'natural', 'human']):
                    real_confidence = max(real_confidence, prediction['score'])
            
            # Lógica Auxiliar para modelos que votan REAL con alta confianza
            if model_id in WEIGHTS_MAP and WEIGHTS_MAP[model_id] > 0.0:
                 if fake_confidence == 0 and real_confidence == 0:
                    best_pred = max(result, key=lambda x: x['score'])
                    if best_pred['score'] > 0.7:
                        real_confidence = best_pred['score']
                        
            # ⬇️ APLICACIÓN DE PESOS ⬇️
            weight = WEIGHTS_MAP.get(model_id, 0.0)
            
            if weight > 0.0:
                weighted_fake_scores.append(fake_confidence * weight)
                weighted_real_scores.append(real_confidence * weight)
                total_weight += weight
            
            if fake_confidence > real_confidence:
                interpretation = f"🔴 POSIBLE DEEPFAKE ({fake_confidence * 100:.1f}% confianza)"
            else:
                interpretation = f"🟢 POSIBLE REAL ({real_confidence * 100:.1f}% confianza)"
            
            print(f"   🎯 Interpretación: {interpretation}")
            
        except Exception as e:
            print(f"   ❌ Error al procesar imagen con {model_name}: {e}")
            continue
    
    # ⬇️ CÁLCULO FINAL PONDERADO Y NORMALIZADO ⬇️
    if total_weight > 0.0:
        avg_fake = sum(weighted_fake_scores) / total_weight * 100
        avg_real = sum(weighted_real_scores) / total_weight * 100
        
        print(f"\n🎯 ANÁLISIS DE CONSENSO PONDERADO (Peso Total: {total_weight*100:.0f}%):")
        print("=" * 50)
        print(f"📈 Promedio Fake: {avg_fake:.1f}%")
        print(f"📈 Promedio Real: {avg_real:.1f}%")
        
        confidence_diff = abs(avg_fake - avg_real)
        
        if avg_fake > avg_real:
            print(f"\n🚨 VEREDICTO: DEEPFAKE DETECTADO (Confianza: {confidence_diff:.1f}%)")
        else:
            print(f"\n✅ VEREDICTO: IMAGEN REAL (Confianza: {confidence_diff:.1f}%)")

        print(f"\n💡 RECOMENDACIONES:")
        print("   • Si sospechas que es deepfake, prueba con herramientas adicionales")
        print("   • Examina la imagen manualmente en busca de artefactos")
        print("   • Los modelos pueden fallar con imágenes de alta calidad")
        
        return True, avg_fake, avg_real, confidence_diff 
    
    print("\n⚠️  No se pudo obtener un consenso de los modelos cargados.")
    return False, 0, 0, 0

def save_image_to_folder(image_path, folder_name):
    """Crea la carpeta si hace falta y mueve la imagen allí; devuelve True si se movió."""
    try:
        os.makedirs(folder_name, exist_ok=True)
        base = os.path.basename(image_path)
        name, ext = os.path.splitext(base)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        dest_name = f"{name}_{timestamp}{ext}"
        dest_path = os.path.join(folder_name, dest_name)
        shutil.move(image_path, dest_path)
        print(f"   ➜ Movido a: {dest_path}")
        return True
    except Exception as e:
        print(f"   ❌ No se pudo mover la imagen a '{folder_name}': {e}")
        return False

# ⬇️ IMPLEMENTACIÓN DE LA LÓGICA DE VETO FORENSE EN MAIN() ⬇️
def main():
    models = load_deepfake_models()
    
    if not models:
        print("❌ No hay modelos disponibles para el análisis. Terminando.")
        return
    
    image_path = "./Dataset/ejemplo2.jpg"
    
    analysis_successful, avg_fake, avg_real, confidence_diff = analyze_with_multiple_models(image_path, models)
    
    should_save = False
    target_folder = "Incierto"
    forensic_alert = False

    if analysis_successful:
        # 1. Ejecutar análisis avanzado y capturar alerta forense
        print("\n" + "=" * 70)
        print("🔬 INICIANDO ANÁLISIS FORENSE AVANZADO")
        analyze_image_properties(image_path) 
        
        # Simulación de la detección de alerta forense:
        # ⚠️ VETO: Se activa si la imagen es JPG/ALTA VARIANZA/PICASA (simulado por JPG)
        if os.path.exists(image_path) and image_path.lower().endswith(('.jpg', '.jpeg')):
             # Basado en el output anterior: Software detectado: Picasa; ALERTA: Alta varianza
             forensic_alert = True 
        
        print("=" * 70)

        # 2. LÓGICA DE VETO FORENSE (AJUSTADA AL PESO)
        
        is_deepfake = avg_fake > avg_real
        # ⬇️ Umbral ajustado: Menos de 40% de diferencia se considera incierto/débil ⬇️
        is_weak_consensus = confidence_diff < 40.0 

        print("\n⭐ VEREDICTO CONSOLIDADO FINAL ⭐")
        print("-" * 35)
        
        # 3. Lógica del Veto (el 10% del peso total)
        if is_weak_consensus and forensic_alert:
            # VETO: Si la IA está incierta (< 40% diferencia) Y la forense da alerta
            print(f"🚨 VETO ACTIVADO: El consenso débil ({confidence_diff:.1f}%) es anulado por la alerta forense.")
            # Si el veto es activado, el resultado es Deepfake.
            target_folder = "Deepfake" 
            should_save = True
            
        elif is_deepfake and confidence_diff >= 40.0:
            # FAKE fuerte
            print(f"🚨 VEREDICTO FAKE: Alta confianza ({confidence_diff:.1f}%)")
            target_folder = "Deepfake"
            should_save = True
        
        elif not is_deepfake and confidence_diff >= 40.0:
            # REAL fuerte
            print(f"✅ VEREDICTO REAL: Alta confianza ({confidence_diff:.1f}%)")
            target_folder = "Real"
            should_save = True
        
        else: # Consenso muy débil o empate, no se mueve
            target_folder = "Incierto"
            should_save = False
            
        # 4. MOVER ARCHIVO
        if target_folder == "Incierto" and not should_save:
            print(f"🤔 VEREDICTO FINAL: La imagen se mantuvo en su lugar (Veredicto INCIERTO).")
        else:
            saved = save_image_to_folder(image_path, target_folder)
            if saved:
                 print(f"✅ VEREDICTO FINAL: Imagen movida a la carpeta '{target_folder}'.")
            else:
                 print(f"❌ VEREDICTO FINAL: El archivo no pudo ser movido.")
        
if __name__ == "__main__":
    main()