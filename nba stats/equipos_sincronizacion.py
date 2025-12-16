from sqlalchemy import create_engine, text
from database import conectar
from nba_api.stats.static import teams 

# 1. Conexión a Base de Datos
engine = create_engine(conectar())

def sincronizar_equipos():
    print("🏀 Obteniendo equipos oficiales de la NBA...")
    nba_teams = teams.get_teams()
    print(f"📋 Se encontraron {len(nba_teams)} equipos en la API.")
    
    print("⏳ Actualizando base de datos en Supabase...")
    count_updated = 0

    for team in nba_teams:
        official_id = team['id']          
        nickname = team['nickname']       
        

        try:
            with engine.begin() as conn:
                result = conn.execute(
                    text("""
                        INSERT INTO teams (team_name, api_team_id)
                        VALUES (:name, :api_id)
                        ON CONFLICT (team_name) DO UPDATE 
                        SET api_team_id = EXCLUDED.api_team_id
                    """),
                    {
                        "name": nickname, 
                        "api_id": official_id
                    }
                )
                
                if result.rowcount > 0:
                    count_updated += 1
                    
        except Exception as e:
            
            print(f"⚠️ Saltando {nickname}: {e}")

    print("------------------------------------------------")
    print(f"✅ Proceso finalizado.")
    print(f"📊 Equipos procesados/actualizados: {count_updated}")
    print("------------------------------------------------")

if __name__ == "__main__":
    sincronizar_equipos()