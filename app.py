# app.py

# -------------------------------
# IMPORTACIONES
# -------------------------------
from flask import Flask, render_template, request, redirect, url_for
from pymongo import MongoClient
from bson.objectid import ObjectId
from dotenv import load_dotenv
import os
from datetime import datetime

# -------------------------------
# CONFIGURACIÓN INICIAL
# -------------------------------

# Cargar variables de entorno desde .env
load_dotenv()

# Crear instancia de Flask
app = Flask(__name__)

# Obtener URI de MongoDB desde variables de entorno
MONGODB_URI = os.getenv("MONGODB_URI")

# Conectar a MongoDB Atlas
client = MongoClient(MONGODB_URI)

# Seleccionar base de datos y colección
db = client["catalogo_resenas"]
coleccion = db["resenas"]

# -------------------------------
# RUTA: LISTAR RESEÑAS
# -------------------------------
@app.route("/", methods=["GET"])
def index():
    """
    Obtiene todas las reseñas ordenadas por fecha descendente
    y las envía a la plantilla.
    """
    resenas = list(coleccion.find().sort("fecha", -1))
    return render_template("index.html", resenas=resenas)

# -------------------------------
# RUTA: AGREGAR RESEÑA
# -------------------------------
@app.route("/agregar", methods=["POST"])
def agregar_resena():
    """
    Inserta una nueva reseña en la base de datos.
    Solo agrega campos opcionales si tienen valor.
    """

    # Obtener datos del formulario
    titulo = request.form.get("titulo")
    tipo = request.form.get("tipo")
    comentario = request.form.get("comentario")
    calificacion = request.form.get("calificacion")
    imagen_url = request.form.get("imagen_url")

    # Crear documento base
    nueva_resena = {
        "titulo": titulo,
        "tipo": tipo,
        "comentario": comentario,
        "fecha": datetime.utcnow()  # Fecha actual
    }

    # Agregar calificación solo si viene con valor
    if calificacion and calificacion.strip() != "":
        try:
            nueva_resena["calificacion"] = int(calificacion)
        except ValueError:
            pass  # Ignorar si no es número válido

    # Agregar imagen_url solo si viene con valor
    if imagen_url and imagen_url.strip() != "":
        nueva_resena["imagen_url"] = imagen_url

    # Insertar en MongoDB
    coleccion.insert_one(nueva_resena)

    return redirect(url_for("index"))

# -------------------------------
# RUTA: ELIMINAR RESEÑA
# -------------------------------
@app.route("/eliminar/<id>", methods=["POST"])
def eliminar_resena(id):
    """
    Elimina una reseña usando su _id de MongoDB.
    """

    try:
        coleccion.delete_one({"_id": ObjectId(id)})
    except Exception:
        pass  # Evitar que la app falle si el id es inválido

    return redirect(url_for("index"))

# -------------------------------
# EJECUCIÓN DE LA APP
# -------------------------------
if __name__ == "__main__":
    app.run(debug=True)