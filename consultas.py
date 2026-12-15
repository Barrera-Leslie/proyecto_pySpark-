import json
import os

CARPETA = "libros"
SALIDA = "salida"


def listar_libros():
    if not os.path.isdir(CARPETA):
        return []

    return sorted(
        f[:-4] for f in os.listdir(CARPETA)
        if f.endswith(".txt")
    )


def describir(libro, n):
    ruta = os.path.join(SALIDA, "vectores", libro + ".json")

    if not os.path.exists(ruta):
        raise ValueError("Primero calcula la matriz")

    with open(ruta, encoding="utf-8") as f:
        pesos = json.load(f)

    top = sorted(
        pesos.items(),
        key=lambda x: x[1],
        reverse=True
    )[:n]

    return [p for p, _ in top]


def recomendar(libro, n):
    ruta = os.path.join(SALIDA, "matriz.json")

    if not os.path.exists(ruta):
        raise ValueError("Primero calcula la matriz")

    with open(ruta, encoding="utf-8") as f:
        datos = json.load(f)

    libros = datos["libros"]

    if libro not in libros:
        raise ValueError(
            "Ese libro no esta en la matriz, vuelve a calcularla"
        )

    fila = datos["matriz"][libros.index(libro)]

    ranking = sorted(
        ((l, s) for l, s in zip(libros, fila) if l != libro),
        key=lambda x: x[1],
        reverse=True
    )

    return [l for l, _ in ranking[:n]]