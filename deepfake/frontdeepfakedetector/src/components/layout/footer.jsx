import logo from "../../assets/img/deepfakeDeteectorV1.png"

function Footer() {
  return (
    <footer className="bg-[#1B4965] text-white mt-auto">
      <div className="container mx-auto px-4 py-8">
        
        {/* Contenido principal del footer */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
          
          {/* Columna 1 - Logo y descripción */}
          <div className="col-span-1 md:col-span-2">
            <div className="flex items-center space-x-3 mb-4">
              <img src={logo} className="w-30" alt="Deepfake Detector Logo"></img>
            </div>
            <p className="text-gray-300 mb-4 max-w-md">
              Sistema de detección de deepfakes que analiza imágenes de personas para determinar 
              la probabilidad de que hayan sido alteradas mediante inteligencia artificial.
            </p>
            <div className="flex space-x-4">
              <a href="#" className="text-gray-300 hover:text-white transition duration-300">
                <span className="sr-only">GitHub</span>
                <svg className="w-6 h-6" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M12 0c-6.626 0-12 5.373-12 12 0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23.957-.266 1.983-.399 3.003-.404 1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.192.694.801.576 4.765-1.589 8.199-6.086 8.199-11.386 0-6.627-5.373-12-12-12z"/>
                </svg>
              </a>
            </div>
          </div>

          <div>
            <h3 className="text-lg font-semibold mb-4">Desarrolladores</h3>
            <ul className="space-y-2 text-gray-300">
              <li>Diego Hernández Vazquez</li>
              <li>Aisha Hernández Villalobos</li>
            </ul>
          </div>

          <div>
            <h3 className="text-lg font-semibold mb-4">Institución</h3>
            <ul className="space-y-2 text-gray-300">
              <li>Tecnológico Nacional de México</li>
              <li>Campus Morelia</li>
              <li>Proyecto Escolar</li>
            </ul>
          </div>

        </div>

        <div className="border-t border-gray-700 mt-8 pt-6">
          <div className="flex flex-col md:flex-row justify-between items-center">
            <p className="text-gray-300 text-sm">
              © {new Date().getFullYear()} Deepfake Detector. Proyecto académico.
            </p>
          </div>
        </div>

      </div>
    </footer>
  );
}

export default Footer;