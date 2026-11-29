

import logging
import os
import tempfile
import time

from logging.handlers import RotatingFileHandler

from flask import Flask, jsonify, request, g

from chat_multimodal import responder_consulta_con_detalle
from metricas import inicializar_metricas, registrar_metrica


app = Flask(__name__)


inicializar_metricas()


# CONFIGURACIÓN DE LOGS

manejador = RotatingFileHandler(
    "api_chatbot.log",
    maxBytes=1_000_000,
    backupCount=3,
    encoding="utf-8"
)

manejador.setLevel(logging.INFO)

manejador.setFormatter(logging.Formatter(
    "%(asctime)s | %(levelname)s | %(message)s"
))

app.logger.addHandler(manejador)
app.logger.setLevel(logging.INFO)


# MONITOREO DE PETICIONES HTTP

@app.before_request
def iniciar_monitoreo():
    g.inicio = time.perf_counter()



@app.after_request
def registrar_peticion(respuesta):

    duracion_ms = (
        time.perf_counter() - g.inicio
    ) * 1000

    # Registrar la petición en el archivo de logs
    app.logger.info(
        "Metodo=%s | Servicio=%s | HTTP=%s | Tiempo=%.2f ms",
        request.method,
        request.path,
        respuesta.status_code,
        duracion_ms
    )

    if respuesta.status_code >= 400:
        try:
            registrar_metrica(
                servicio=request.path,
                mecanismo="error_http",
                intencion=None,
                resultado_visual=None,
                tiempo_ms=duracion_ms,
                codigo_http=respuesta.status_code
            )

        except Exception:
            app.logger.exception(
                "No fue posible registrar la métrica de error"
            )

    return respuesta


@app.route("/api/salud", methods=["GET"])
def verificar_salud():

    return jsonify({
        "estado": "activo",
        "mensaje": "API del chatbot funcionando correctamente"
    }), 200


@app.route("/api/chat", methods=["POST"])
def consultar_chatbot():

    datos = request.get_json(silent=True)

    if not isinstance(datos, dict):
        return jsonify({
            "error": "Debes enviar un JSON válido."
        }), 400

    pregunta = datos.get("pregunta")

    if not isinstance(pregunta, str) or not pregunta.strip():
        return jsonify({
            "error": "Debes proporcionar una pregunta válida."
        }), 400

    pregunta = pregunta.strip()

    try:
        inicio = time.perf_counter()

        respuesta, detalle = responder_consulta_con_detalle(
            pregunta
        )

        duracion_ms = (
            time.perf_counter() - inicio
        ) * 1000

        registrar_metrica(
            servicio="/api/chat",
            mecanismo=detalle["mecanismo"],
            intencion=detalle["intencion"],
            resultado_visual=detalle["resultado_visual"],
            tiempo_ms=duracion_ms,
            codigo_http=200
        )

        return jsonify({
            "pregunta": pregunta,
            "respuesta": respuesta
        }), 200

    except Exception:
        app.logger.exception(
            "Error al procesar la consulta de texto"
        )

        return jsonify({
            "error": "No fue posible procesar la consulta."
        }), 500


@app.route("/api/chat/imagen", methods=["POST"])
def consultar_chatbot_imagen():

    pregunta = request.form.get("pregunta", "").strip()
    imagen = request.files.get("imagen")

    if not pregunta:
        return jsonify({
            "error": "Debes proporcionar una pregunta."
        }), 400

    if imagen is None or not imagen.filename:
        return jsonify({
            "error": "Debes adjuntar una imagen."
        }), 400

    extension = os.path.splitext(
        imagen.filename
    )[1].lower()

    if extension not in [".jpg", ".jpeg", ".png"]:
        return jsonify({
            "error": "Solo se permiten imágenes JPG o PNG."
        }), 400

    ruta_imagen = None

    try:
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=extension
        ) as archivo:

            imagen.save(archivo)
            ruta_imagen = archivo.name

        inicio = time.perf_counter()

        respuesta, detalle = responder_consulta_con_detalle(
            pregunta,
            ruta_imagen=ruta_imagen
        )

        duracion_ms = (
            time.perf_counter() - inicio
        ) * 1000

        registrar_metrica(
            servicio="/api/chat/imagen",
            mecanismo=detalle["mecanismo"],
            intencion=detalle["intencion"],
            resultado_visual=detalle["resultado_visual"],
            tiempo_ms=duracion_ms,
            codigo_http=200
        )

        return jsonify({
            "pregunta": pregunta,
            "respuesta": respuesta
        }), 200

    except Exception:
        app.logger.exception(
            "Error al procesar la consulta con imagen"
        )

        return jsonify({
            "error": "No fue posible procesar la imagen."
        }), 500

    finally:
        if ruta_imagen and os.path.exists(ruta_imagen):
            os.remove(ruta_imagen)

# MANEJO DE ERRORES HTTP

@app.errorhandler(400)
def error_solicitud(error):

    return jsonify({
        "error": "Solicitud incorrecta. Revisa los datos enviados."
    }), 400


@app.errorhandler(404)
def error_no_encontrado(error):

    return jsonify({
        "error": "El servicio solicitado no existe."
    }), 404


@app.errorhandler(500)
def error_interno(error):

    app.logger.error(
        "Error interno del servidor",
        exc_info=True
    )

    return jsonify({
        "error": "Ocurrió un error interno al procesar la solicitud."
    }), 500



if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
