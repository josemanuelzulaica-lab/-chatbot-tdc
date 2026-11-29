from functools import lru_cache

UMBRAL_CONFIANZA_VISUAL = 0.80

from agente_inteligente import orientar_respuesta
from motor_reglas import generar_respuesta


@lru_cache(maxsize=1)
def obtener_clasificador_visual():
    from clasificador_visual import cargar_clasificador_visual

    return cargar_clasificador_visual()


def responder_consulta(pregunta, ruta_imagen=None):
    respuesta = generar_respuesta(pregunta)

    if ruta_imagen is None:
        return respuesta

    from clasificador_visual import clasificar_imagen_con_confianza

    modelo, categorias = obtener_clasificador_visual()
    categoria, confianza = clasificar_imagen_con_confianza(
        ruta_imagen, modelo, categorias
    )

    if confianza < UMBRAL_CONFIANZA_VISUAL:
        return respuesta

    respuesta_orientada = orientar_respuesta(pregunta, respuesta, categoria)
    if respuesta_orientada == respuesta:
        return respuesta

    nombres_categorias = {
        "pago_contactless": "Pago sin contacto",
        "tarjeta_fisica": "Tarjeta física",
        "otras": "Otras imágenes",
    }
    nombre = nombres_categorias.get(categoria, categoria)
    return f"{respuesta_orientada}\nCategoría predicha: {nombre}"