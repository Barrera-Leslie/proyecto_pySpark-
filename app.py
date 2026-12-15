from flask import Flask, jsonify, request, send_from_directory
import descarga

app = Flask(__name__, static_folder="static", static_url_path="/static")


@app.route("/")
def inicio():
    return send_from_directory("page", "index.html")


@app.route("/api/descargar", methods=["POST"])
def descargar():
    n = int(request.json.get("cantidad", 0))
    if not 1 <= n <= 100:
        return jsonify(error="La cantidad debe ser entre 1 y 100"), 400
    try:
        bajados = descarga.descargar_libros(n)
    except Exception:
        app.logger.exception("Error al descargar")
        return jsonify(error="No se pudieron descargar los libros. Revisa tu internet."), 500
    return jsonify(total=len(bajados), libros=bajados)


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)