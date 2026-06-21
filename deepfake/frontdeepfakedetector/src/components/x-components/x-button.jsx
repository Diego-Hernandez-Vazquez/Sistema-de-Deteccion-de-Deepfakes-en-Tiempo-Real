// x-button.jsx
function Button({ disabled = false, isAnalyzing = false }) {
  return (
    <button
      type="submit"
      disabled={disabled}
      className={`w-full bg-gradient-to-r from-[#5FA8D3] to-[#1B4965] text-white font-bold py-5 px-8 rounded-xl shadow-lg transform transition-all duration-200 flex items-center justify-center space-x-3 group text-lg ${
        disabled 
          ? 'opacity-50 cursor-not-allowed' 
          : 'hover:from-blue-400 hover:to-[#1B4965] hover:scale-105'
      }`}
    >
      {isAnalyzing ? (
        <>
          <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
          <span className="text-xl">Analizando...</span>
        </>
      ) : (
        <>
          <svg
            className="w-6 h-6 group-hover:scale-110 transition-transform duration-200"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth="2"
              d="M13 10V3L4 14h7v7l9-11h-7z"
            />
          </svg>
          <span className="text-xl">Analizar Imagen</span>
        </>
      )}
    </button>
  );
}

export default Button;