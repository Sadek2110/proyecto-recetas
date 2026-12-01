# API de Recetas con IA y FastAPI

Genera recetas estructuradas en JSON usando **Google Gemini** o **Groq** a través del cliente estándar `openai`, con validación Pydantic, CORS configurable, caché en memoria y pruebas automatizadas con `pytest`.

## Instalación local

```bash
python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt
```

Copia `.env.ejemplo` a `.env`, deja activo el bloque de tu proveedor y pega tu API key.

## Uso

```bash
# Arrancar la API (puerto 8000)
fastapi dev main.py

# Servir el cliente web (en otra terminal, puerto 5500)
python -m http.server 5500
```

- Documentación interactiva: `http://127.0.0.1:8000/docs`
- Ejemplo de endpoint: `http://127.0.0.1:8000/recetas/generar?tipo=postres&cantidad=3&idioma=español&sin=gluten`
- Cliente web: `http://localhost:5500/index.html`

## Tests

```bash
pytest -v
```

## Estructura

```
proyecto_recetas/
├── main.py            # API FastAPI con salida estructurada, CORS y caché
├── hola.py            # API introductoria (Parte 3 y Ejercicio 4: /sumar)
├── index.html         # Cliente web responsive
├── test_main.py       # Pruebas unitarias con pytest + TestClient
├── requirements.txt   # Dependencias Python
├── .env.ejemplo       # Plantilla de variables de entorno (sin secretos)
├── .python-version    # Versión de Python para Render
├── Dockerfile         # Contenedor de la API
├── Dockerfile.web     # Contenedor Nginx para el cliente web
├── render.yaml        # Blueprint opcional para Render
└── .gitignore         # Excluye .env y .venv
```
