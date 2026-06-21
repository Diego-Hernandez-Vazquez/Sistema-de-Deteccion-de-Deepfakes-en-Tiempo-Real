function Image(){
    return(
        <div className="border-3 border-dashed border-blue-300 rounded-2xl p-8 hover:border-blue-500 transition-all duration-300 bg-blue-50/50 hover:bg-blue-50 group cursor-pointer">
            <input
              type="file"
              accept="image/*"
              className="hidden"
              id="file-upload"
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
                  Selecciona una imagen
                </p>
                <p className="text-gray-500 text-sm">Haz clic para subir</p>
                <div className="flex justify-center items-center space-x-4 text-xs text-gray-400 mt-2">
                  <span>JPG</span>
                  <span>•</span>
                  <span>PNG</span>
                </div>
              </div>
            </label>
          </div>

    );
}

export default Image;