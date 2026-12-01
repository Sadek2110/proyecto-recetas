from fastapi import FastAPI

app = FastAPI(title="Hola FastAPI — Parte 3 y Ejercicio 4")


@app.get("/")
def inicio():
    return {"mensaje": "¡Hola, mundo!"}


@app.get("/saludo")
def saludo(nombre: str, veces: int = 1):
    return {"mensaje": ("Hola, " + nombre + "! ") * veces}


@app.get("/sumar")
def sumar(a: float, b: float):
    """Ejercicio 4: suma dos números recibidos como query parameters."""
    return {"resultado": a + b}
