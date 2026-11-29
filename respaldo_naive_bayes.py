from functools import lru_cache

from base_conocimientos import intenciones
from preprocesamiento_texto import preprocesar_texto
from representacion_texto import (
    crear_vectorizador,
    vectorizar_entrenamiento,
    vectorizar_textos
)
from clasificador_intenciones import entrenar_clasificador


@lru_cache(maxsize=1)
def cargar_modelo_texto():
    textos = []
    etiquetas = []

    for nombre, datos in intenciones.items():
        for pregunta in datos["dudas"]:
            textos.append(preprocesar_texto(pregunta))
            etiquetas.append(nombre)

    vectorizador = crear_vectorizador()
    X_entreno = vectorizar_entrenamiento(
        textos, vectorizador
    )

    modelo = entrenar_clasificador(
        X_entreno, etiquetas
    )

    return modelo, vectorizador


def identificar_intencion_nb(pregunta, umbral_diferencia=0.10):
    modelo, vectorizador = cargar_modelo_texto()

    texto = preprocesar_texto(pregunta)
    X = vectorizar_textos([texto], vectorizador)

    if X.nnz == 0:
        return None

    probabilidades = modelo.predict_proba(X)[0]

    indices = probabilidades.argsort()[::-1][:2]

    primera = probabilidades[indices[0]]
    segunda = probabilidades[indices[1]]

    diferencia = primera - segunda

    if diferencia >= umbral_diferencia:
        return modelo.classes_[indices[0]]

    return None