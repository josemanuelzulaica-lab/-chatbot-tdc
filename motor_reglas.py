
from base_conocimientos import intenciones
from interprete_intenciones import identificar_intencion
from respaldo_naive_bayes import identificar_intencion_nb


def generar_respuesta_con_detalle(pregunta):

    intencion = identificar_intencion(pregunta)

    if intencion is not None:
        return (
            intenciones[intencion]["respuesta"],
            "reglas",
            intencion
        )

    intencion = identificar_intencion_nb(pregunta)

    if intencion is not None:
        return (
            intenciones[intencion]["respuesta"],
            "naive_bayes",
            intencion
        )

    respuesta = (
        "Lo siento, no logré entender tu duda. "
        "Puedo ayudarte con dudas sobre pagos, intereses, "
        "fechas de corte y tarjetas de crédito."
    )

    return respuesta, "fallback", None

def generar_respuesta(pregunta):
    respuesta, mecanismo, intencion = generar_respuesta_con_detalle(
        pregunta
    )
    return respuesta
