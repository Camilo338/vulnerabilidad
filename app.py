import hashlib
import json
import logging
import os
import pickle
import random
import re
import sqlite3
import subprocess
import traceback

from flask import Flask, Response, request, redirect

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

DB_PATH = "usuarios_demo.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS usuarios "
        "(id INTEGER PRIMARY KEY, usuario TEXT, password TEXT, rol TEXT)"
    )
    conn.execute("SELECT COUNT(*) FROM usuarios")
    if conn.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0] == 0:
        conn.execute(
            "INSERT INTO usuarios (usuario, password, rol) VALUES (?, ?, ?)",
            ("admin", "admin123", "admin"),
        )
        conn.execute(
            "INSERT INTO usuarios (usuario, password, rol) VALUES (?, ?, ?)",
            ("camilo", "12345", "user"),
        )
        conn.commit()
    return conn


@app.route("/login")
def login():
    usuario = request.args.get("usuario", "")
    password = request.args.get("password", "")
    conn = get_connection()
    sql = "SELECT * FROM usuarios WHERE usuario = '" + usuario + \
          "' AND password = '" + password + "'"
    filas = conn.execute(sql).fetchall()
    registrar_intento_login(usuario, password)
    return json.dumps([dict(zip(["id", "usuario", "password", "rol"], f)) for f in filas])


@app.route("/saludo")
def saludo():
    nombre = request.args.get("nombre", "")
    html = "<html><body><h1>Hola, " + nombre + "</h1></body></html>"
    return Response(html, mimetype="text/html")


API_KEY = "FAKE-DEMO-API-KEY-1234567890abcdef"
DB_PASSWORD = "SuperSecreta#2024"


def conectar_servicio_externo():
    return "Conectando con API_KEY=" + API_KEY


@app.route("/registrar", methods=["POST"])
def registrar():
    usuario = request.form.get("usuario", "")
    password = request.form.get("password", "")
    hash_debil = hashlib.md5(password.encode()).hexdigest()
    guardar_usuario(usuario, password)
    return json.dumps({"usuario": usuario, "hash": hash_debil})


def hash_password(password):
    return hashlib.md5(password.encode()).hexdigest()


@app.route("/archivo")
def archivo():
    nombre_archivo = request.args.get("nombre", "")
    ruta_base = "/var/app/adjuntos/"
    ruta_completa = ruta_base + nombre_archivo
    try:
        with open(ruta_completa, "r", encoding="utf-8") as f:
            contenido = f.read()
        return Response(contenido, mimetype="text/plain")
    except Exception as err:
        return Response(manejar_error(err), status=500)


@app.route("/ping")
def ping():
    host = request.args.get("host", "localhost")
    resultado = subprocess.run(
        "ping -c 1 " + host, shell=True, capture_output=True, text=True
    )
    return Response(resultado.stdout, mimetype="text/plain")


@app.route("/config", methods=["POST"])
def config():
    payload = request.get_data()
    datos = pickle.loads(payload)
    return json.dumps({"ok": True, "tipo": str(type(datos))})


def deserializar_configuracion(payload_bytes):
    return pickle.loads(payload_bytes)


@app.route("/token")
def token():
    return json.dumps({"token": generar_token_sesion()})


def generar_token_sesion():
    return str(random.random())[2:]


def buscar_usuario_nosql(filtro_crudo):
    logger.info("[NoSQL] db.usuarios.find_one(%s)", filtro_crudo)
    return filtro_crudo


def registrar_intento_login(usuario, password):
    logger.info("Intento de login -> usuario: %s, password: %s", usuario, password)


def guardar_usuario(usuario, password_texto_plano):
    conn = get_connection()
    conn.execute(
        "INSERT INTO usuarios (usuario, password, rol) VALUES (?, ?, ?)",
        (usuario, password_texto_plano, "user"),
    )
    conn.commit()


@app.route("/usuarios/eliminar")
def eliminar_usuario_endpoint():
    id_a_eliminar = request.args.get("id", type=int)
    return json.dumps({"eliminado": eliminar_usuario(id_a_eliminar)})


def eliminar_usuario(id_a_eliminar):
    conn = get_connection()
    conn.execute("DELETE FROM usuarios WHERE id = ?", (id_a_eliminar,))
    conn.commit()
    return True


@app.route("/validar-email")
def validar_email_endpoint():
    email = request.args.get("email", "")
    return json.dumps({"valido": validar_email(email)})


def validar_email(email):
    patron_inseguro = re.compile(r"^([a-zA-Z0-9]+)+@([a-zA-Z0-9]+)+\.[a-zA-Z]{2,}$")
    return bool(patron_inseguro.match(email))


def manejar_error(err):
    return json.dumps({
        "error": True,
        "mensaje": str(err),
        "traceback": traceback.format_exc(),
    })


@app.route("/ir")
def redireccionar():
    url_destino = request.args.get("url", "/")
    return redirect(url_destino)


if __name__ == "__main__":
    app.run(host="localhost", port=8000, debug=False)
