import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
from sqlalchemy import create_engine, text
from database import conectar

engine = create_engine(conectar().url)

# ============================
# FUNCIONES
# ============================
def cargar_equipos():
    with engine.connect() as conn:
        df = pd.read_sql("SELECT team_name FROM Teams ORDER BY team_name", conn)
    combo_equipo["values"] = df["team_name"].tolist()

def mostrar_jugadores():
    equipo = combo_equipo.get()
    if not equipo:
        return

    sql = text("""
        SELECT p.player_id, p.first_name, p.last_name, p.position
        FROM Players p
        JOIN Teams t ON p.team_id = t.team_id
        WHERE t.team_name = :team
    """)

    with engine.connect() as conn:
        df = pd.read_sql(sql, conn, params={"team": equipo})

    tabla.delete(*tabla.get_children())
    for _, row in df.iterrows():
        tabla.insert("", "end", values=list(row))

def agregar_jugador():
    fn = entry_fn.get()
    ln = entry_ln.get()
    pos = entry_pos.get().upper()
    team = combo_equipo.get()

    if not all([fn, ln, pos, team]):
        messagebox.showerror("Error", "Complete todos los campos")
        return

    with engine.begin() as conn:
        team_id = conn.execute(
            text("SELECT team_id FROM Teams WHERE team_name = :team"),
            {"team": team}
        ).scalar()

        conn.execute(
            text("""
                INSERT INTO Players (first_name, last_name, position, team_id)
                VALUES (:fn, :ln, :pos, :team)
            """),
            {"fn": fn, "ln": ln, "pos": pos, "team": team_id}
        )

    mostrar_jugadores()
    messagebox.showinfo("Éxito", "Jugador agregado")

# ============================
# INTERFAZ
# ============================
root = tk.Tk()
root.title("🏀 NBA STATS 2025")
root.geometry("700x500")

frame = tk.Frame(root)
frame.pack(pady=10)

combo_equipo = ttk.Combobox(frame, width=30)
combo_equipo.grid(row=0, column=0, padx=5)

btn_ver = tk.Button(frame, text="Ver Jugadores", command=mostrar_jugadores)
btn_ver.grid(row=0, column=1, padx=5)

tabla = ttk.Treeview(root, columns=("ID", "Nombre", "Apellido", "Posición"), show="headings")
for col in tabla["columns"]:
    tabla.heading(col, text=col)
tabla.pack(expand=True, fill="both", pady=10)

form = tk.Frame(root)
form.pack(pady=10)

entry_fn = tk.Entry(form)
entry_ln = tk.Entry(form)
entry_pos = tk.Entry(form)

entry_fn.grid(row=0, column=0, padx=5)
entry_ln.grid(row=0, column=1, padx=5)
entry_pos.grid(row=0, column=2, padx=5)

btn_add = tk.Button(form, text="Agregar Jugador", command=agregar_jugador)
btn_add.grid(row=0, column=3, padx=5)

cargar_equipos()
root.mainloop()