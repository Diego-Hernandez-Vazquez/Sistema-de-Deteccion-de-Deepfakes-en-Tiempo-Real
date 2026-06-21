import { useState, useRef, useEffect } from "react";
import Button from "../x-components/x-button";
import H2 from "../x-components/x-h2";
import Icon from "../x-components/x-icon";
import WithoutImage from "../x-components/x-wait";
import { ImageDetectionService } from "../../services/deepfakeApi";
import Fake from "../result/fake";
import Real from "../result/real";
import Incierto from "../result/incierto";

function Detector2() {
  const [selectedFile, setSelectedFile] = useState(null);
  const [fileName, setFileName] = useState("");
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analysisResult, setAnalysisResult] = useState(null);
  const [error, setError] = useState("");
  const [apiStatus, setApiStatus] = useState("checking");
  const fileInputRef = useRef(null);

  useEffect(() => {
    ImageDetectionService.checkApiStatus()
      .then((status) => {
        console.log("API Status:", status);
        setApiStatus("connected");
      })
      .catch((err) => {
        console.error("Error conectando con API:", err);
        setApiStatus("disconnected");
        setError("No se pudo conectar con el servidor de análisis.");
      });
  }, []);

  const handleFileSelect = (event) => {
    const file = event.target.files[0];
    if (!file) return;

    // Usar el servicio para validar
    const validation = ImageDetectionService.validateFile(file);

    if (!validation.isValid) {
      setError(validation.errors[0]);
      return;
    }

    setSelectedFile(file);
    setFileName(file.name);
    setError("");
    setAnalysisResult(null);
  };

  const handleAnalyze = async (event) => {
    event.preventDefault();

    if (!selectedFile) {
      setError("Por favor, selecciona una imagen primero.");
      return;
    }

    if (apiStatus !== "connected") {
      setError("El servidor de análisis no está disponible.");
      return;
    }

    setIsAnalyzing(true);
    setError("");

    try {
      const result = await ImageDetectionService.analyzeImage(selectedFile);
      setAnalysisResult(result);
    } catch (err) {
      setError(err.message || "Error al analizar la imagen.");
      console.error("Error:", err);
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleReset = () => {
    setSelectedFile(null);
    setFileName("");
    setAnalysisResult(null);
    setError("");
    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  };

  // Usar métodos del servicio
  const getResultColor = () => {
    if (!analysisResult) return "gray";
    return ImageDetectionService.getResultColor(analysisResult.es_deepfake);
  };

  const getVerdictText = () => {
    if (!analysisResult) return "";
    return ImageDetectionService.getVerdictText(analysisResult.veredicto);
  };

  const hasForensicAlerts = () => {
    return (
      analysisResult &&
      analysisResult.property_alerts &&
      analysisResult.property_alerts.length > 0
    );
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 to-indigo-100 p-6">
      <div className="bg-white rounded-2xl shadow-2xl p-8 w-full max-w-6xl transform transition-all duration-300 hover:shadow-2xl">
        {/* Header con icono */}
        <div className="text-center mb-12">
          <Icon />
          <H2 />
          <p className="text-gray-600 text-lg">
            Analiza imágenes de personas para detectar manipulaciones con inteligencia
            artificial
          </p>
        </div>

        {/* Mensaje de error */}
        {error && (
          <div className="mb-6 bg-red-50 border border-red-200 rounded-xl p-4">
            <p className="text-red-600 text-center">{error}</p>
          </div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 items-start">
          {/* Subida de archivos */}
          <div className="space-y-6">
            <form className="space-y-6" onSubmit={handleAnalyze}>
              <div className="border-3 border-dashed border-blue-300 rounded-2xl p-8 hover:border-blue-500 transition-all duration-300 bg-blue-50/50 hover:bg-blue-50 group cursor-pointer">
                <input
                  ref={fileInputRef}
                  type="file"
                  accept="image/jpeg, image/jpg, image/png, image/webp, image/gif, image/bmp"
                  className="hidden"
                  id="file-upload"
                  onChange={handleFileSelect}
                />
                <label
                  htmlFor="file-upload"
                  className="cursor-pointer block text-center"
                >
                  <div className="w-20 h-20 mx-auto mb-4 bg-white rounded-2xl flex items-center justify-center shadow-md group-hover:shadow-lg transition-shadow duration-300">
                    <svg
                      className="w-10 h-10 text-[#5FA8D3] group-hover:text-blue-500 transition-colors duration-300"
                      fill="none"
                      stroke="currentColor"
                      viewBox="0 0 24 24"
                    >
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth="2"
                        d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"
                      />
                    </svg>
                  </div>
                  <div className="space-y-2">
                    <p className="text-[#5FA8D3] group-hover:text-blue-500 font-semibold text-lg transition-colors duration-200">
                      {selectedFile
                        ? "Imagen seleccionada"
                        : "Selecciona una imagen"}
                    </p>
                    <p className="text-gray-500 text-sm">
                      {selectedFile
                        ? "Haz clic para cambiar"
                        : "Haz clic para subir"}
                    </p>
                    <div className="flex justify-center items-center space-x-4 text-xs text-gray-400 mt-2">
                      <span>JPG</span>
                      <span>•</span>
                      <span>PNG</span>
                    </div>
                  </div>
                </label>
              </div>

              {/* Información del archivo */}
              <div className="bg-gray-50 rounded-xl p-6 text-center">
                {selectedFile ? (
                  <div>
                    <p className="text-gray-700 font-medium text-base">
                      {fileName}
                    </p>
                    <p className="text-gray-500 text-sm mt-1">
                      Tamaño: {(selectedFile.size / 1024 / 1024).toFixed(2)} MB
                    </p>
                    <button
                      type="button"
                      onClick={handleReset}
                      className="mt-2 text-red-500 hover:text-red-700 text-sm"
                    >
                      Eliminar archivo
                    </button>
                  </div>
                ) : (
                  <div>
                    <p className="text-gray-500 text-base">
                      Ningún archivo seleccionado
                    </p>
                    <p className="text-gray-400 text-sm mt-1">
                      Tamaño máximo: 10MB
                    </p>
                  </div>
                )}
              </div>

              <Button
                disabled={
                  isAnalyzing || !selectedFile || apiStatus !== "connected"
                }
                isAnalyzing={isAnalyzing}
              />
            </form>
          </div>

          {/* Resultados y estadísticas */}
          <div className="space-y-6">
            <div className="bg-gradient-to-br from-[#CAE9FF]-50 to-[#CAE9FF] rounded-2xl border-2 border-blue-200 p-8 h-full">
              <div className="text-center mb-6">
                <h3 className="text-2xl font-bold text-gray-800 mb-2">
                  Resultados del Análisis
                </h3>
                <p className="text-gray-600">
                  {analysisResult
                    ? "Análisis completado"
                    : selectedFile
                    ? "Listo para analizar"
                    : "Sube una imagen para comenzar el análisis de deepfake"}
                </p>
              </div>

              {/* Resultados */}
              <div className="bg-white rounded-xl p-6 border border-gray-200 text-center">
                {isAnalyzing ? (
                  <div className="py-8">
                    <div className="w-16 h-16 mx-auto mb-4 bg-gray-100 rounded-full flex items-center justify-center animate-pulse">
                      <svg
                        className="w-8 h-8 text-gray-400"
                        fill="none"
                        stroke="currentColor"
                        viewBox="0 0 24 24"
                      >
                        <path
                          strokeLinecap="round"
                          strokeLinejoin="round"
                          strokeWidth="2"
                          d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
                        />
                      </svg>
                    </div>
                    <p className="text-gray-500 text-lg">
                      Analizando imagen...
                    </p>
                    <p className="text-gray-400 text-sm mt-2">
                      Esto puede tomar unos segundos
                    </p>
                  </div>
                ) : analysisResult ? (
                  <div className="space-y-4">
                    <div
                      className={`text-4xl mb-4 flex justify-center ${
                        getResultColor() === "red"
                          ? "text-red-500"
                          : getResultColor() === "green"
                          ? "text-green-500"
                          : "text-yellow-500"
                      }`}
                    >
                      {analysisResult.es_deepfake === true ? (
                        <Fake />
                      ) : analysisResult.es_deepfake === false ? (
                        <Real />
                      ) : (
                        <Incierto />
                      )}
                    </div>
                    <h4
                      className={`text-2xl font-bold ${
                        getResultColor() === "red"
                          ? "text-red-600"
                          : getResultColor() === "green"
                          ? "text-green-600"
                          : "text-yellow-600"
                      }`}
                    >
                      {getVerdictText()}
                    </h4>

                    {/* Detalles del análisis */}
                    <div className="mt-6 text-left space-y-3">
                      <div className="flex justify-between">
                        <span className="text-sm text-gray-500">
                          <strong>Tiempo de procesamiento:</strong>
                        </span>
                        <span className="text-sm font-semibold">
                          {analysisResult.processing_time
                            ? `${analysisResult.processing_time.toFixed(2)}s`
                            : "N/A"}
                        </span>
                      </div>
                      {/* Puntuaciones */}
                      <div className="pt-2 border-t border-gray-100">
                        <div className="flex justify-between">
                          <span className="text-sm text-gray-500">
                            <strong>Puntuación Fake:</strong>
                          </span>
                          <span className="text-sm font-semibold">
                            {analysisResult.puntuaciones
                              ? `${analysisResult.puntuaciones.fake_score}%`
                              : "N/A"}
                          </span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-sm text-gray-500">
                            <strong>Puntuación Real:</strong>
                          </span>
                          <span className="text-sm font-semibold">
                            {analysisResult.puntuaciones
                              ? `${analysisResult.puntuaciones.real_score}%`
                              : "N/A"}
                          </span>
                        </div>
                      </div>
                      {/* Alertas forenses */}
                      {hasForensicAlerts() && (
                        <div className="mt-3 p-3 bg-yellow-50 rounded-lg border border-yellow-200">
                          <p className="text-sm font-semibold text-yellow-700 mb-2">
                            ⚠ Alertas Detectadas
                          </p>
                          <ul className="space-y-1">
                            {analysisResult.property_alerts.map(
                              (alert, index) => (
                                <li
                                  key={index}
                                  className="text-xs text-yellow-600 flex items-start"
                                >
                                  <span className="mr-1">•</span>
                                  <span>{alert.alerta}</span>
                                </li>
                              )
                            )}
                          </ul>
                        </div>
                      )}
                    </div>
                  </div>
                ) : (
                  <WithoutImage />
                )}
              </div>

              {/* Estadísticas */}
              <div className="mt-8 grid grid-cols-2 gap-4">
                <div className="bg-white rounded-xl p-4 text-center border border-gray-200">
                  <div className="text-2xl font-bold text-[#1B4965]">
                    {analysisResult?.puntuaciones
                      ? `${analysisResult.puntuaciones.fake_score}%`
                      : "0%"}
                  </div>
                  <div className="text-gray-500 text-sm">
                    Probabilidad Deepfake
                  </div>
                </div>
                <div className="bg-white rounded-xl p-4 text-center border border-gray-200">
                  <div className="text-2xl font-bold text-gray-500">
                    {analysisResult?.confidence_score
                      ? `${analysisResult.confidence_score.toFixed(2)}%`
                      : "0%"}
                  </div>
                  <div className="text-gray-500 text-sm">
                    Confianza del Análisis
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Detector2;
