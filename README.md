# API de Recetas con FastAPI

Proyecto de la U5 (Estructuras de control en Python). Es una API hecha con FastAPI que devuelve recetas en JSON usando Gemini o Groq mediante el cliente `openai`, junto con una página web sencilla para consultarlas.

## Cómo arrancarlo en local

```bash
python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt
```

Copia `.env.ejemplo` a `.env`, deja activo el proveedor que prefieras (Gemini o Groq) y pon tu clave.

```bash
# Terminal 1: API en el puerto 8000
fastapi dev main.py

# Terminal 2: web en el puerto 5500
python -m http.server 5500
```

- Documentación interactiva: `http://127.0.0.1:8000/docs`
- Ejemplo: `http://127.0.0.1:8000/recetas/generar?tipo=postres&cantidad=3&sin=gluten`
- Cliente web: `http://localhost:5500/index.html`

## Pruebas

```bash
pytest -v
```

## Archivos

- `main.py`: API principal (salida estructurada con Pydantic, CORS, caché, límite de peticiones por IP y cabeceras de seguridad).
- `hola.py`: API de prueba de la Parte 3 con el endpoint `/sumar`.
- `index.html` y `web/`: cliente web y su contenedor Nginx.
- `test_main.py`: pruebas con `pytest` y `TestClient` simulando la IA.
- `Dockerfile`, `render.yaml`, `.python-version`, `.env.ejemplo` y `requirements.txt`.
