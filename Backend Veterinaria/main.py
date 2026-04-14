from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
import sqlite3

app = FastAPI()

# Database setup
def get_db_connection():
    conn = sqlite3.connect('veterinaria.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS servicios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        costo REAL NOT NULL
    )''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS atenciones (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        duenio TEXT NOT NULL,
        mascota TEXT NOT NULL,
        servicio TEXT NOT NULL,
        fecha TEXT NOT NULL
    )''')
    conn.commit()
    conn.close()

init_db()

# Pydantic models
class ServicioIn(BaseModel):
    nombre: str
    costo: float

class ServicioOut(BaseModel):
    id: int
    nombre: str
    costo: float

class AtencionIn(BaseModel):
    duenio: str
    mascota: str
    servicio: str

# Endpoints
@app.post('/servicios', response_model=ServicioOut)
def agregar_servicio(servicio: ServicioIn):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO servicios (nombre, costo) VALUES (?, ?)', (servicio.nombre, servicio.costo))
    conn.commit()
    servicio_id = cursor.lastrowid
    conn.close()
    return {"id": servicio_id, "nombre": servicio.nombre, "costo": servicio.costo}

@app.get('/servicios', response_model=List[ServicioOut])
def listar_servicios():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM servicios')
    servicios = cursor.fetchall()
    conn.close()
    return [{"id": s["id"], "nombre": s["nombre"], "costo": s["costo"]} for s in servicios]

from datetime import datetime

@app.post('/atenciones')
def agregar_atencion(atencion: AtencionIn):
    fecha_actual = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO atenciones (duenio, mascota, servicio, fecha) VALUES (?, ?, ?, ?)',
                   (atencion.duenio, atencion.mascota, atencion.servicio, fecha_actual))
    conn.commit()
    conn.close()
    return {"mensaje": "Atención registrada correctamente", "fecha": fecha_actual}
