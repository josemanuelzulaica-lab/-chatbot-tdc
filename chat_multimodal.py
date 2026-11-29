
from functools import lru_cache

from agente_inteligente import orientar_respuesta
from motor_reglas import generar_respuesta_con_detalle

UMBRAL_CONFIANZA_VISUAL = 0.80


@lru_cache(maxsize=1)
def obtener_clasificador_visual():
    from clasificador_visual import cargar_clasificador_visual
    return cargar_clasificador_visual()


def responder_consulta_con_detalle(pregunta, ruta_imagen=None):

   
    respuesta, mecanismo, intencion = generar_respuesta_con_detalle(
        pregunta
    )

    detalle = {
        "mecanismo": mecanismo,
        "intencion": intencion,
        "resultado_visual": "sin_imagen"
    }


    if ruta_imagen is None:
        return respuesta, detalle

    from clasificador_visual import clasificar_imagen_con_confianza

    modelo, categorias = obtener_clasificador_visual()

    categoria, confianza = clasificar_imagen_con_confianza(
        ruta_imagen, modelo, categorias
    )

  
    if confianza < UMBRAL_CONFIANZA_VISUAL:
        detalle["resultado_visual"] = "rechazada"
        return respuesta, detalle


    respuesta_orientada = orientar_respuesta(
        pregunta, respuesta, categoria
    )

    if respuesta_orientada == respuesta:
        detalle["resultado_visual"] = "aceptada_sin_cambio"
        return respuesta, detalle

   
    detalle["resultado_visual"] = "aceptada_con_cambio"

    nombres_categorias = {
        "pago_contactless": "Pago sin contacto",
        "tarjeta_fisica": "Tarjeta física",
        "otras": "Otras imágenes",
    }

    nombre = nombres_categorias.get(categoria, categoria)

    respuesta_final = (
        f"{respuesta_orientada}\n"
        f"Categoría predicha: {nombre}"
    )

    return respuesta_final, detalle


def responder_consulta(pregunta, ruta_imagen=None):
    respuesta, detalle = responder_consulta_con_detalle(
        pregunta, ruta_imagen
    )

    return respuesta
