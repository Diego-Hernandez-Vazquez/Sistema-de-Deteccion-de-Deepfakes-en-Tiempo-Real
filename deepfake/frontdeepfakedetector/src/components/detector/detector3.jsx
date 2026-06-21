import Button from "../x-components/x-button";
import H2 from "../x-components/x-h2";
import WithoutImage from "../x-components/x-wait";
import UploadImage from "../x-components/x-image";

function Detector3() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 p-6">
      <div className="m-10 text-center">
        <H2/>
        {/*Formulario para subir la imagen */}
        <form className="bg-white rounded-2xl shadow-xl p-8 mb-8 animate-fade-up space-y-6">
          <UploadImage/>
          {/*BOTON para enviar la imagen al back */}
          <Button />
        </form>
        {/*Mostrar resultados */}
        <div className="bg-white rounded-2xl shadow-xl p-8 mb-4 animate-fade-up space-y-3">
          <WithoutImage/>
        </div>
      </div>
    </div>
  );
}

export default Detector3;
