"""Web del analizador. Ejecutar: python app.py"""
from pathlib import Path

from flask import Flask, Response, render_template, request

from analizador import analizar
from analizador.informe import a_texto

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024  # 2 MB
app.config["MAX_FORM_MEMORY_SIZE"] = 2 * 1024 * 1024
EJEMPLOS = {p.stem: p for p in sorted((Path(__file__).parent / "ejemplos").glob("*.eml"))}


@app.route("/", methods=["GET", "POST"])
def inicio():
    entrada, resultado, error = "", None, None
    if request.method == "POST":
        archivo = request.files.get("archivo")
        if archivo and archivo.filename:
            entrada = archivo.read().decode("utf-8", "replace")
        else:
            entrada = request.form.get("entrada", "")
        try:
            resultado = analizar(entrada)
        except ValueError as e:
            error = str(e)
    elif request.args.get("ejemplo") in EJEMPLOS:
        entrada = EJEMPLOS[request.args["ejemplo"]].read_text(encoding="utf-8")
    return render_template("index.html", entrada=entrada, r=resultado, error=error, ejemplos=EJEMPLOS)


@app.post("/informe")
def informe():
    try:
        texto = a_texto(analizar(request.form.get("entrada", "")))
    except ValueError as e:
        return Response(str(e), 400, mimetype="text/plain")
    return Response(texto, mimetype="text/plain", headers={
        "Content-Disposition": "attachment; filename=informe-phishing.txt"})


@app.errorhandler(413)
def demasiado_grande(_):
    return render_template("index.html", entrada="", r=None, ejemplos=EJEMPLOS,
                           error="El correo pesa más de 2 MB."), 413


@app.after_request
def cabeceras(resp):
    resp.headers["Content-Security-Policy"] = "default-src 'self'; frame-ancestors 'none'"
    resp.headers["X-Content-Type-Options"] = "nosniff"
    return resp


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)  # solo accesible desde tu equipo
