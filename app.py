from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector

app = Flask(__name__)
CORS(app)

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "TU_CONTRASEÑA_MYSQL",
    "database": "sst_crud"
}

def get_db():
    return mysql.connector.connect(**DB_CONFIG)

@app.get("/api/reportes")
def listar_reportes():
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM reportes_sst ORDER BY id DESC")
    datos = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(datos)

@app.post("/api/reportes")
def crear_reporte():
    body = request.get_json()
    conn = get_db()
    cursor = conn.cursor()
    sql = """
        INSERT INTO reportes_sst (fecha, area, tipo, estado, descripcion)
        VALUES (%s, %s, %s, %s, %s)
    """
    valores = (
        body["fecha"],
        body["area"],
        body["tipo"],
        body.get("estado", "Abierto"),
        body["descripcion"]
    )
    cursor.execute(sql, valores)
    conn.commit()
    nuevo_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return jsonify({"mensaje": "Reporte creado", "id": nuevo_id}), 201

@app.put("/api/reportes/<int:id>")
def actualizar_reporte(id):
    body = request.get_json()
    conn = get_db()
    cursor = conn.cursor()
    sql = """
        UPDATE reportes_sst
        SET estado = %s, descripcion = COALESCE(%s, descripcion)
        WHERE id = %s
    """
    valores = (body["estado"], body.get("descripcion"), id)
    cursor.execute(sql, valores)
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"mensaje": "Reporte actualizado"})

@app.delete("/api/reportes/<int:id>")
def eliminar_reporte(id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM reportes_sst WHERE id = %s", (id,))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"mensaje": "Reporte eliminado"})

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
