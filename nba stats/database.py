import os
from dotenv import load_dotenv

load_dotenv()  

def conectar():
    url = os.getenv("SUPABASE_URL")

    if not url:
        raise ValueError("SUPABASE_URL no encontrada en .env")

    return url
