import time
import pandas as pd
from sqlalchemy import create_engine, text
from database import conectar

# Conexión a la base de datos
try:
    engine = create_engine(conectar())
except Exception as e:
    print("❌ Error de conexión al inicio:", e)

def probar_conexion():
    print("⏳ Probando conexión...")
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
            print("✅ ¡Conexión exitosa a Supabase!")
    except Exception as e:
        print(f"❌ Error: {e}")

def ver_equipos():
    print("\n--- Lista de Equipos ---")
    with engine.connect() as conn:
        result = conn.execute(text("SELECT team_id, team_name FROM teams ORDER BY team_name"))
        equipos = result.fetchall()
        for eq in equipos:
            print(f"ID: {eq.team_id} | {eq.team_name}")

def ver_jugadores_por_equipo():
    print("\n--- Ver Jugadores y Estadísticas ---")
    try:
        equipo_input = input("Escribe el nombre del equipo (ej. Lakers): ").strip()
        
        with engine.connect() as conn:
            
            res_team = conn.execute(
                text("SELECT team_id, team_name FROM teams WHERE team_name ILIKE :nombre"),
                {"nombre": f"%{equipo_input}%"}
            ).fetchone()

            if not res_team:
                print("❌ Equipo no encontrado.")
                return

            team_id = res_team[0]
            team_real_name = res_team[1]

            print(f"\n🏀 Roster de {team_real_name} (Temp. 2024-25)")
            print(f"{'JUGADOR':<30} {'POS':<5} {'PTS':<5} {'REB':<5} {'AST':<5}")
            print("-" * 55)

            
            result = conn.execute(
                text("""
                    SELECT first_name, last_name, position, ppg, rpg, apg 
                    FROM players 
                    WHERE team_id = :tid 
                    ORDER BY ppg DESC
                """),
                {"tid": team_id}
            )

            jugadores = result.fetchall()

            if not jugadores:
                print("⚠️ No hay jugadores registrados.")
            
            for j in jugadores:
                full_name = f"{j.first_name} {j.last_name}"
                ppg = j.ppg if j.ppg is not None else 0.0
                rpg = j.rpg if j.rpg is not None else 0.0
                apg = j.apg if j.apg is not None else 0.0
                
                print(f"{full_name:<30} {j.position:<5} {ppg:<5.1f} {rpg:<5.1f} {apg:<5.1f}")
            print("-" * 55)

    except Exception as e:
        print(f"❌ Error: {e}")

def insertar_jugador_manual():
    print("\n--- Insertar Jugador Manual ---")
    first = input("Nombre: ")
    last = input("Apellido: ")
    pos = input("Posición (G, F, C): ")
    try:
        with engine.begin() as conn:
            # Asignamos al equipo ID 1 por defecto si no se especifica
            conn.execute(
                text("INSERT INTO players (first_name, last_name, position, team_id) VALUES (:f, :l, :p, 1)"),
                {"f": first, "l": last, "p": pos}
            )
        print("✅ Jugador agregado exitosamente.")
    except Exception as e:
        print(f"❌ Error: {e}")

# --- FUNCIONES DE EXPORTACIÓN ---

def menu_exportar():
    print("\n📂 --- MENÚ DE EXPORTACIÓN ---")
    print("1. Exportar todo a CSV (Excel)")
    print("2. Exportar todo a JSON")
    print("3. Generar Backup SQL (INSERTs)")
    print("4. Volver")
    
    opcion = input("Elige una opción: ")
    
    if opcion == "4":
        return

    print("⏳ Descargando datos de la base de datos...")
    
    try:
        # Usamos Pandas para bajar todo de una vez
        query = """
        SELECT p.first_name, p.last_name, p.position, t.team_name, 
               p.ppg as Puntos, p.rpg as Rebotes, p.apg as Asistencias
        FROM players p
        JOIN teams t ON p.team_id = t.team_id
        """
        df = pd.read_sql(query, engine)
        
        if opcion == "1":
            archivo = "nba_datos.csv"
            df.to_csv(archivo, index=False, encoding='utf-8')
            print(f"✅ ¡Listo! Archivo creado: {archivo}")
            
        elif opcion == "2":
            archivo = "nba_datos.json"
            df.to_json(archivo, orient='records', indent=4)
            print(f"✅ ¡Listo! Archivo creado: {archivo}")
            
        elif opcion == "3":
            archivo = "backup_nba.sql"
            with open(archivo, 'w', encoding='utf-8') as f:
                f.write("-- Backup generado por NBA System\n")
                f.write("CREATE TABLE IF NOT EXISTS backup_players (first_name TEXT, last_name TEXT, position TEXT, team TEXT, pts REAL, reb REAL, ast REAL);\n\n")
                
                for index, row in df.iterrows():

                    f_name = row['first_name'].replace("'", "''")
                    l_name = row['last_name'].replace("'", "''")
                    
                    valores = f"'{f_name}', '{l_name}', '{row['position']}', '{row['team_name']}', {row['Puntos'] or 0}, {row['Rebotes'] or 0}, {row['Asistencias'] or 0}"
                    f.write(f"INSERT INTO backup_players VALUES ({valores});\n")
            
            print(f"✅ ¡Listo! Script SQL generado: {archivo}")

    except Exception as e:
        print(f"❌ Error exportando: {e}")

# --- MENÚ PRINCIPAL ---

def main():
    while True:
        print("\n🏀 NBA STATS SYSTEM 2025")
        print("1. Probar conexión")
        print("2. Ver equipos")
        print("3. Ver jugadores por equipo (con Stats)")
        print("4. Insertar jugador manual")
        print("5. 📂 EXPORTAR DATOS (CSV/JSON/SQL)")
        print("6. Salir")
        
        opcion = input("\nElige una opción: ")

        if opcion == "1":
            probar_conexion()
        elif opcion == "2":
            ver_equipos()
        elif opcion == "3":
            ver_jugadores_por_equipo()
        elif opcion == "4":
            insertar_jugador_manual()
        elif opcion == "5":
            menu_exportar()
        elif opcion == "6":
            print("¡Hasta luego!")
            break
        else:
            print("Opción no válida.")

if __name__ == "__main__":
    main()