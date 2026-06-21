// services/imageDetectionService.js

const API_URL = "http://127.0.0.1:8000";

export class ImageDetectionService {
  // Verificar estado de la API
  static async checkApiStatus() {
    try {
      const response = await fetch(`${API_URL}/`);
      if (!response.ok) {
        throw new Error(`API no disponible: ${response.status}`);
      }
      return await response.json();
    } catch (error) {
      console.error("Error conectando con la API:", error);
      throw error;
    }
  }

  // Analizar imagen para detección de deepfake
  static async analyzeImage(imageFile) {
    const formData = new FormData();
    formData.append("file", imageFile);

    try {
      const response = await fetch(`${API_URL}/api/detectar-deepfake/`, {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || `Error: ${response.status}`);
      }

      const data = await response.json();
      return this.normalizeResponse(data);
    } catch (error) {
      console.error("Error analizando imagen:", error);
      throw error;
    }
  }

  // Normalizar la respuesta de la API al formato que espera tu componente
  static normalizeResponse(apiResponse) {
    if (!apiResponse.success || !apiResponse.analysis) {
      throw new Error("Respuesta inválida de la API");
    }

    const analysis = apiResponse.analysis;

    return {
      // Campos principales
      es_deepfake: analysis.is_deepfake,
      veredicto: analysis.verdict,

      // Puntuaciones
      puntuaciones: {
        fake_score: parseFloat(analysis.fake_score.toFixed(2)),
        real_score: parseFloat(analysis.real_score.toFixed(2)),
        confidence_diff: parseFloat(
          Math.abs(analysis.fake_score - analysis.real_score).toFixed(2)
        ),
      },

      // Información adicional
      filename: analysis.filename,
      confidence_score: analysis.confidence_score,
      model_confidence: apiResponse.model_confidence,
      model_used: apiResponse.model_used,
      processing_time: analysis.processing_time,

      // Alertas y sugerencias
      property_alerts: analysis.forensic_alerts
        ? analysis.forensic_alerts.map((alert) => ({
            alerta: alert,
            tipo: this.classifyAlertType(alert),
          }))
        : [],

      suggestions: analysis.suggestions || [],
    };
  }

  // Clasificar el tipo de alerta
  static classifyAlertType(alert) {
    const warningIndicators = [
      "alta compresión",
      "sin metadatos",
      "calidad baja",
      "sospechoso",
    ];
    const criticalIndicators = [
      "manipulado",
      "artefactos",
      "inconsistente",
      "deepfake",
    ];

    const lowerAlert = alert.toLowerCase();

    if (
      criticalIndicators.some((indicator) => lowerAlert.includes(indicator))
    ) {
      return "critical";
    } else if (
      warningIndicators.some((indicator) => lowerAlert.includes(indicator))
    ) {
      return "warning";
    }

    return "info";
  }

  // Determinar color basado en el resultado
  static getResultColor(isDeepfake) {
    if (isDeepfake === true) return "red";
    if (isDeepfake === false) return "green";
    return "yellow";
  }

  static getVerdictText(veredicto) {
    if (!veredicto) return "Resultado no disponible";
    return veredicto;
  }

  // Validar archivo
  static validateFile(file) {
    const errors = [];

    // Validar tamaño
    if (file.size > 10 * 1024 * 1024) {
      errors.push("El archivo es demasiado grande. Máximo 10MB.");
    }

    // Validar tipo
    const validTypes = [
      "image/jpeg",
      "image/jpg",
      "image/png",
      "image/webp",
      "image/gif",
      "image/bmp",
    ];
    if (!validTypes.includes(file.type)) {
      errors.push("Tipo de archivo no válido. Use JPG, PNG, WEBP, GIF o BMP.");
    }

    // Validar nombre
    if (file.name.length > 100) {
      errors.push("El nombre del archivo es demasiado largo.");
    }

    return {
      isValid: errors.length === 0,
      errors,
    };
  }
}
