

def orientar_respuesta(pregunta, respuesta_original, categoria_imagen=None):

    if categoria_imagen is None:
        return respuesta_original

    texto = pregunta.lower()
    contexto_compra = any(
        frase in texto
        for frase in (
            "pagar con mi tarjeta",
            "pagar en tienda",
            "pagar en una tienda",
            "pagar en establecimiento",
            "comprar con mi tarjeta",
            "comprar en tienda",
            "pago sin contacto",
            "contactless",
            "terminal",
        )
    )
    contexto_deuda = any(
        palabra in texto
        for palabra in (
            "deuda", "interes", "mínimo", "minimo", "fecha de pago",
            "estado de cuenta", "saldo", "mensualidad",
        )
    )

    if contexto_compra and not contexto_deuda:
        if categoria_imagen == "pago_contactless":
            return (
                "Si el establecimiento acepta pagos sin contacto y tu tarjeta "
                "tiene esta función, puedes acercarla a la terminal. "
                "Sigue las indicaciones que aparezcan para completar la compra."
            )
        if categoria_imagen == "tarjeta_fisica":
            return (
                "Puedes usar tu tarjeta física para comprar en comercios "
                "que la acepten, siempre que esté activa. La forma de pago "
                "dependerá de las opciones que permita la terminal."
            )

    return respuesta_original