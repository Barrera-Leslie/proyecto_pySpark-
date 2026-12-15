from flask import Flask, jsonify, request, send_from_directory

import consultas
import descarga
import spark_calc

app = Flask(__name__, static_folder="static", static_url_path="/static")


@app.route("/")
def inicio():
    return send_from_directory("page", "index.html")


@app.route("/api/libros")
def libros():
    return jsonify(consultas.listar_libros())


@app.route("/api/descargar", methods=["POST"])
def descargar():
    n = int(request.json.get("cantidad", 0))

    if not 1 <= n <= 100:
        return jsonify(error="La cantidad debe ser entre 1 y 100"), 400

    try:
        bajados = descarga.descargar_libros(n)
    except Exception as e:
        app.logger.exception("Error al descargar")
        return jsonify(
            error="No se pudieron descargar los libros. Revisa tu conexión a internet e intenta de nuevo."
        ), 500

    return jsonify(total=len(bajados), libros=bajados)


@app.route("/api/calcular", methods=["POST"])
def calcular():
    try:
        total = spark_calc.calcular()
    except ValueError as e:
        return jsonify(error=str(e)), 400
    except Exception as e:
        app.logger.exception("Error al calcular")
        return jsonify(
            error="No se pudo calcular la matriz. Revisa la terminal para ver el detalle del error."
        ), 500

    return jsonify(total=total)


@app.route("/api/describir", methods=["POST"])
def describir():
    datos = request.json

    try:
        palabras = consultas.describir(datos["libro"], int(datos["n"]))
    except ValueError as e:
        return jsonify(error=str(e)), 400

    return jsonify(resultado=palabras)


@app.route("/api/recomendar", methods=["POST"])
def recomendar():
    datos = request.json

    try:
        libros = consultas.recomendar(datos["libro"], int(datos["n"]))
    except ValueError as e:
        return jsonify(error=str(e)), 400

    return jsonify(resultado=libros)


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)