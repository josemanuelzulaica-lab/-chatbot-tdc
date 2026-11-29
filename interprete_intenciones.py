
import unicodedata
from nltk.tokenize import word_tokenize
from base_conocimientos import intenciones

palabras_comunes = {
    "que", "es", "la", "el", "los", "las",
    "de", "del", "mi", "mis", "tu", "un",
    "una", "para", "por", "con", "en",
    "me", "puedes", "quiero", "quisiera",
    "saber", "como",
    "cuando", "si", "se", "a"
}

lema = {
    "pagar": "pago",
    "pagos": "pago",
    "intereses": "interes",
    "funcionan": "funcionamiento",
    "comprar": "compra",
    "compras": "compra",
    "tiendas": "tienda",
    "activo": "activar",
    "activacion": "activar",
    "deuda": "saldo",
    "codigo": "cvv",
    "seguridad": "cvv",
    "dinamico": "cvv",
    "encuentro": "encontrar",
    "encuentra": "encontrar"
}

def procesar_pregunta(texto):

    texto = texto.lower()
    texto = "".join(
        caracter for caracter in unicodedata.normalize("NFD", texto)
        if unicodedata.category(caracter) != "Mn"
    )

    texto = "".join(
        caracter for caracter in texto
        if caracter.isalnum() or caracter.isspace()
    )
    
    return word_tokenize(texto, language="spanish", preserve_line=True)


def obtener_palabras_clave(texto):

    palabras = procesar_pregunta(texto)
    palabras_clave = []

    for palabra in palabras:
        if palabra not in palabras_comunes:
            palabra = lema.get(palabra, palabra)
            palabras_clave.append(palabra)

    return palabras_clave


def identificar_intencion(pregunta):

    palabras_cliente = set(obtener_palabras_clave(pregunta))

    mejor_intencion = None
    mayor_coincidencia = 0

    for nombre_intencion, datos in intenciones.items():

        for duda in datos["dudas"]:

            palabras_duda = set(obtener_palabras_clave(duda))

            if not palabras_duda:
                continue

            coincidencias = len(palabras_cliente & palabras_duda)
            porcentaje = coincidencias / len(palabras_duda)

            if porcentaje > mayor_coincidencia:
                mayor_coincidencia = porcentaje
                mejor_intencion = nombre_intencion
    if mayor_coincidencia >= 0.70:
        return mejor_intencion
    return None
