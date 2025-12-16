import time
from sqlalchemy import create_engine, text
from database import conectar

# endpoint para ver estadísticas de TODA la liga
from nba_api.stats.endpoints import leaguedashplayerstats

# 1. Conexión a Base de Datos
engine = create_engine(conectar())

def sincronizar_estadisticas():
    print("🏀 Obteniendo estadísticas de la temporada 2024-25...")
    print("⏳ Esto puede tardar unos segundos mientras la NBA procesa los datos...")

    try:

        stats = leaguedashplayerstats.LeagueDashPlayerStats(
            season='2024-25',
            per_mode_detailed='PerGame' 
        )
        data = stats.get_normalized_dict()
        jugadores_stats = data['LeagueDashPlayerStats']
        
        print(f"📊 Se descargaron datos de {len(jugadores_stats)} jugadores.")
        print("💾 Guardando en Supabase...")

        count_updated = 0

        with engine.begin() as conn:
            for jug in jugadores_stats:
                # Datos que nos interesan de la API
                api_id = jug['PLAYER_ID']
                pts = jug['PTS']  # Puntos
                reb = jug['REB']  # Rebotes
                ast = jug['AST']  # Asistencias
                gp = jug['GP']    # Partidos Jugados

                result = conn.execute(
                    text("""
                        UPDATE players
                        SET 
                            ppg = :pts,
                            rpg = :reb,
                            apg = :ast,
                            gp = :gp
                        WHERE api_player_id = :api_id
                    """),
                    {
                        "pts": pts,
                        "reb": reb,
                        "ast": ast,
                        "gp": gp,
                        "api_id": api_id
                    }
                )
                
                if result.rowcount > 0:
                    count_updated += 1

        print("------------------------------------------------")
        print(f"✅ ¡Éxito! Estadísticas actualizadas.")
        print(f"📈 Jugadores actualizados: {count_updated}")
        print("------------------------------------------------")

    except Exception as e:
        print(f"❌ Ocurrió un error: {e}")

if __name__ == "__main__":
    sincronizar_estadisticas()