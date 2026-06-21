# Deepfake Detector (Frontend Interface)

**Arquitectura:** Single Page Application (SPA)  
**Tecnologías Clave:** React, Vite, JavaScript/JSX  
**Comunicación de Red:** API REST / Fetch

---

## Descripción del Componente
Este sub-repositorio contiene la interfaz gráfica de usuario (GUI) del Sistema de Detección de Deepfakes. Fue diseñada bajo principios de usabilidad para permitir que cualquier usuario, sin importar su nivel de conocimientos técnicos, pueda verificar la autenticidad de una imagen de manera intuitiva y rápida.

La aplicación gestiona la validación de archivos del lado del cliente (tamaño, formato), el envío seguro de la carga útil (*payload*) hacia el servidor Backend, y el renderizado dinámico de los resultados del análisis forense (Score de falsedad, veredicto y tiempo de procesamiento).

---

## Configuración y Despliegue Local

### 1. Instalación de Dependencias
Asegúrate de contar con Node.js instalado. Abre una terminal en este directorio y ejecuta:
```bash
npm install
```

(Nota: Si encuentras advertencias de vulnerabilidades en dependencias de desarrollo, ejecuta npm audit fix para un parcheo seguro)

### 2. Configuración de Entorno (Conexión al Backend)
Por defecto, la interfaz está configurada para comunicarse con el servidor Backend local. Asegúrate de que las variables de entorno o el archivo de configuración de la API (ej. deepfakeApi.js) apunten a la dirección correcta del servidor FastAPI:

### 2. Configuración de Entorno (Conexión al Backend)
Por defecto, la interfaz está configurada para comunicarse con el servidor Backend local. Asegúrate de que las variables de entorno o el archivo de configuración de la API (ej. `deepfakeApi.js`) apunten a la dirección correcta del servidor FastAPI:

```javascript
const API_BASE_URL = "[http://127.0.0.1:8000](http://127.0.0.1:8000)";
```

### 3. Levantamiento del Servidor de Desarrollo
Para iniciar la interfaz en modo desarrollo con recarga en caliente (Hot-Module Replacement):

```bash
npm run dev
```

La aplicación estará disponible en tu navegador en: http://localhost:5173

## Manejo de Errores y Tolerancia a Fallos

El Frontend implementa un sistema robusto de manejo de excepciones de red. Si el servidor Backend no está disponible o rechaza la conexión por políticas de CORS, el cliente atrapará el error (ERR_CONNECTION_TIMED_OUT / Failed to fetch) y renderizará una advertencia amigable al usuario en la interfaz, evitando el colapso de la aplicación.