import Button from "../x-components/x-button";
import H2 from "../x-components/x-h2"
import Icon from "../x-components/x-icon";
import UploadImage from "../x-components/x-image";
import WithoutImage from "../x-components/x-wait";

function Detector() {
  return (
    <div className="min-h-screen flex bg-gradient-to-br from-white to-[#BEE9E8] p-4">
      <div className="flex-1 flex flex-col items-center justify-center text-center px-8">
        <H2/>
        <p className="text-gray-700 text-lg mb-6 max-w-md">
          Este es un sistema para la detección de Deepfakes de forma facil y sencilla.
        </p>
        <ol className="text-gray-600 text-base list-decimal list-inside space-y-2 text-left">
          <li>Sube tu imagen o video en formato compatible.</li>
          <li>Espera unos segundos mientras procesamos los datos.</li>
          <li>
            Revisa el resultado para saber si es un deepfake o una imagen
            auténtica.
          </li>
        </ol>
        <p className="mt-6 text-sm text-gray-500">
          ⚠️ Tus archivos se procesan de forma segura y no se almacenan en
          nuestros servidores.
        </p>
      </div>

      <div className="bg-white rounded-2xl shadow-2xl p-8 max-w-lg w-full transform transition-all duration-300 hover:shadow-2xl">
        <div className="text-center mb-8">
          <Icon/>
          <H2/>
          <p className="text-gray-600 mt-2">
            Sube tu imagen para detectar manipulaciones
          </p>
        </div>

        {/* Para mandar al back*/}
        <form className="space-y-6">
          <UploadImage/>
          <Button/>
        </form>

        {/* Sección de resultados */}
        <div className="mt-8 p-6 bg-gradient-to-r from-blue-50 to-purple-50 rounded-2xl border border-blue-200 text-center">
         <WithoutImage/>
         </div>
      </div>
    </div>
  );
}

export default Detector;
