# Sistema de Detección de Deepfakes en Tiempo Real

**Autores:** Diego Hernández Vázquez & Aisha Hernández Villalobos  
**Asesoría Técnica:** MC Aurelio Amaury Coria Ramírez  
**Institución:** Instituto Tecnológico de Morelia - Ingeniería en Sistemas Computacionales  
**Naturaleza del Proyecto:** Caso de Estudio Arquitectónico / Investigación Tecnológica (2025)

---

## Resumen Ejecutivo
La proliferación de contenidos multimedia manipulados mediante Inteligencia Artificial (Deepfakes) representa una amenaza crítica para la seguridad de la información y la confianza digital. Estudios de la investigación asociada revelaron que un **77.8%** de los usuarios encuestados manifestó alta preocupación por el potencial de la desinformación.

Este proyecto abordó dicha problemática mediante el diseño e implementación de un sistema web de verificación capaz de operar en **tiempo real**. El reto de ingeniería radicó en implementar modelos de *Deep Learning* que fueran lo suficientemente precisos para detectar anomalías visuales, pero lo bastante ligeros para ejecutarse con baja latencia sin requerir hardware especializado del lado del usuario final.

---

## Arquitectura del Sistema

El sistema fue diseñado bajo una arquitectura cliente-servidor desacoplada, asegurando escalabilidad y separación de responsabilidades:

1. **Frontend (Capa de Presentación):** Interfaz web intuitiva desarrollada en React/Vite, diseñada para facilitar el acceso a usuarios sin conocimientos técnicos, permitiendo la carga ágil de imágenes y la visualización del análisis forense.
2. **Backend (Capa Lógica & API):** Construido con FastAPI, se encarga de la recepción, preprocesamiento y orquestación de los datos multimedia.
3. **Motor de IA (Capa de Inferencia):** Implementa un enfoque híbrido. Utiliza *Vision Transformers (ViT)* para la extracción de características profundas y delega la clasificación final a un modelo *Ensemble* optimizado para ejecución en CPU.

![Interfaz de Usuario del Detector](./img/interfaz_frontend.png)
*Figura 1: Interfaz gráfica del cliente (Frontend) renderizando el análisis predictivo de una imagen cargada y comunicándose asíncronamente con la API.*

---

## Entrenamiento y Métricas de Rendimiento

El núcleo de IA fue validado utilizando conjuntos de datos (*datasets*) estándar de la industria especializados en análisis forense digital, específicamente *FaceForensics++* y *Celeb-DF*. 

Tras la integración del modelo de Scikit-Learn y el motor de PyTorch al Backend, el sistema arrojó las siguientes métricas en pruebas de producción:

| Métrica de Evaluación | Resultado Obtenido | Análisis de Ingeniería |
| :--- | :--- | :--- |
| **Precisión del Modelo (Accuracy)** | **88%** | Logrado sobre el conjunto de pruebas desafiante de Celeb-DF, validando la eficacia del modelo ligero. |
| **Tiempo de Respuesta (Latencia)** | **< 2 segundos** | Inferencia directa (ej. 1.95s en carga). Confirma el cumplimiento de la directiva de funcionamiento en **tiempo real**. |

![Procesamiento en Backend](./img/consola_backend.png)
*Figura 2: Registro de consola (Backend) demostrando la recepción del payload, la ejecución del modelo Ensemble y el tiempo de respuesta optimizado (1.95s) arrojando alta confianza.*

---

## Estructura del Repositorio

Para visualizar la documentación técnica de cada componente, por favor navega a sus respectivos directorios:

* [**`/backend`**](./backend) - Código fuente de la API RESTful, motor de Inteligencia Artificial y scripts de entrenamiento.
* [**`/frontend`**](./frontend) - Código fuente de la interfaz de usuario en React/Vite y consumo de API.

---

## Conclusión y Valor Técnico
El desarrollo de este sistema demostró empíricamente que es viable democratizar la seguridad digital. Se logró un equilibrio (*trade-off*) altamente efectivo entre velocidad y precisión, demostrando que no siempre se requiere hardware masivo (GPUs dedicadas) para detectar amenazas avanzadas si se aplica una arquitectura de software inteligente. Este prototipo demuestra valor no solo como un hito de ingeniería, sino como una herramienta didáctica para mitigar la vulnerabilidad social ante los deepfakes.