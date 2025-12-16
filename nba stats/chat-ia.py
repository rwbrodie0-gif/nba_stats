# fase 1 - importar librerias
import os
from dotenv import load_dotenv
from google import genai
load_dotenv()

# fase 2 - guardar los datos del .env en la variable correspondiente
gemini_key = os.environ.get("GOOGLE_GEMINI_KEY")

# fase 3 - crear la conexiones con la api de genai
client = genai.Client(api_key=gemini_key) #fu**k google
gemini_model = "gemini-2.5-flash"
chat = client.chats.create(model=gemini_model)

# fase 4 - configuramos el loop principal
while True:
    mensaje: str = input(">")
    if mensaje == "exit".lower():
        respuesta = chat.send_message(message="voy a salir del chat, despidete en un parrafo de 2 oraciones maximo de esta conversacion")
        print(respuesta.text)
        break
    respuesta = chat.send_message(mensaje)
    print(respuesta.text)