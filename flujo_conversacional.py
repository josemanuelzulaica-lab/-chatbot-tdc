from motor_reglas import generar_respuesta

def iniciar_chatbot():

    print("asistente : Hola este chat es para poder responder dudas sobre tus tarjetas de crédito.")
    print("Puede preguntar sobre pagos, intereses y alguno otros temas.")
    print("Escribe 'salir' para terminar la conversación.")

    while True:

        pregunta = input("\nCliente: ").strip()

        if pregunta.lower() == ("salir" or "adios" or "bye" or "gracias") :
            print("asistente: Gracias por tu visita")
            break

        if not pregunta:
            print("asistente: Por favor, escribe tu duda.")
            continue

        respuesta = generar_respuesta(pregunta)

        print("asistente:", respuesta)
