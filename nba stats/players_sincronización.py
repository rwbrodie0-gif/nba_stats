import time
from sqlalchemy import create_engine, text
from database import conectar


from nba_api.stats.static import teams
from nba_api.stats.endpoints import commonteamroster


engine = create_engine(conectar())

def obtener_equipos_db():
    """Trae los nombres de tus equipos desde Supabase."""
    with engine.connect() as conn:
        
        result = conn.execute(
            text("SELECT team_id, team_name FROM Teams ORDER BY team_name")
        )
        return result.fetchall()

def obtener_id_oficial(nombre_equipo):
    """Busca el ID oficial de la NBA usando el nombre del equipo."""
    nba_teams = teams.get_teams()
   
    for team in nba_teams:
        if team['nickname'] == nombre_equipo or team['full_name'] == nombre_equipo:
            return team['id']
    return None

def insertar_jugador(player, team_id_db):
    """Guarda el jugador en Supabase."""
    try:
        with engine.begin() as conn:
            conn.execute(
                text("""
                    INSERT INTO players (first_name, last_name, position, team_id, api_player_id)
                    VALUES (:first, :last, :pos, :team, :api_id)
                    ON CONFLICT (api_player_id) DO UPDATE 
                    SET 
                        first_name = EXCLUDED.first_name,
                        last_name = EXCLUDED.last_name,
                        team_id = EXCLUDED.team_id,
                        position = EXCLUDED.position
                """),
                {
                    "first": player['PLAYER'], 
                    "last": "", 
                    "pos": player['POSITION'],
                    "team": team_id_db,
                    "api_id": player['PLAYER_ID']
                }
            )
    except Exception as e:
        print(f"⚠️ Error SQL: {e}")

def main():
    print("🏀 Iniciando sincronización con NBA Oficial...")
    equipos_db = obtener_equipos_db()
    
    print(f"📋 Procesando {len(equipos_db)} equipos...")

    for index, (team_id_db, team_name) in enumerate(equipos_db, 1):
        
        
        official_id = obtener_id_oficial(team_name)
        
        if not official_id:
            print(f"⚠️ No encontré ID oficial para: {team_name}")
            continue

        print(f"[{index}/{len(equipos_db)}] 📥 Descargando roster de {team_name} (ID Oficial: {official_id})...")

        try:

            roster = commonteamroster.CommonTeamRoster(team_id=official_id, season='2024-25')
            data = roster.get_normalized_dict() 
            jugadores = data['CommonTeamRoster']

            if jugadores:
                count = 0
                for jug in jugadores:
                   
                    nombre_completo = jug['PLAYER'].split(" ", 1)
                    first = nombre_completo[0]
                    last = nombre_completo[1] if len(nombre_completo) > 1 else ""

                    
                    player_dict = {
                        'PLAYER': first, 
                        'POSITION': jug['POSITION'],
                        'PLAYER_ID': jug['PLAYER_ID'] 
                    }
                    
                   
                    with engine.begin() as conn:
                        conn.execute(
                            text("""
                                INSERT INTO players (first_name, last_name, position, team_id, api_player_id)
                                VALUES (:first, :last, :pos, :team, :api_id)
                                ON CONFLICT (api_player_id) DO UPDATE 
                                SET team_id = EXCLUDED.team_id
                            """),
                            {
                                "first": first,
                                "last": last,
                                "pos": jug['POSITION'],
                                "team": team_id_db,
                                "api_id": jug['PLAYER_ID']
                            }
                        )
                    count += 1
                print(f"   ✅ {count} jugadores guardados.")
            else:
                print("   ⚠️ Roster vacío.")

           
            time.sleep(1.5) 

        except Exception as e:
            print(f"❌ Error con {team_name}: {e}")
            time.sleep(5) 

    print("🏁 ¡Sincronización completada con éxito!")

if __name__ == "__main__":
    main()