import hashlib
import json
import logging
import os
import pickle
import random
import re
import subprocess

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

USUARIOS = [
    {"id": 1, "usuario": "admin", "password": "admin123", "rol": "admin"},
    {"id": 2, "usuario": "camilo", "password": "12345", "rol": "user"},
]


def execute_query(sql):
    """Simula un driver de base de datos ejecutando SQL crudo."""
    logger.info("[DB] Ejecutando: %s", sql)
    return USUARIOS


def login(usuario, password):
    sql = "SELECT * FROM usuarios WHERE usuario = '" + usuario + \
          "' AND password = '" + password + "'"
    return execute_query(sql)


def render_saludo(nombre):
    return "<html><body><h1>Hola, " + nombre + "</h1></body></html>"


API_KEY = "FAKE-DEMO-API-KEY-1234567890abcdef"
DB_PASSWORD = "SuperSecreta#2024"


def conectar_servicio_externo():
    return "Conectando con API_KEY=" + API_KEY


def hash_password(password):
    return hashlib.md5(password.encode()).hexdigest()


def leer_archivo_adjunto(nombre_archivo):
    ruta_base = "/var/app/adjuntos/"
    ruta_completa = ruta_base + nombre_archivo
    with open(ruta_completa, "r", encoding="utf-8") as f:
        return f.read()


def hacer_ping(host):
    resultado = os.popen("ping -c 1 " + host).read()
    return resultado


def deserializar_configuracion(payload_bytes):
    return pickle.loads(payload_bytes)


def generar_token_sesion():
    return str(random.random())[2:]


def buscar_usuario_nosql(filtro_crudo):
    logger.info("[NoSQL] db.usuarios.find_one(%s)", filtro_crudo)
    return filtro_crudo


def registrar_intento_login(usuario, password):
    logger.info("Intento de login -> usuario: %s, password: %s", usuario, password)


def guardar_usuario(usuario, password_texto_plano):
    USUARIOS.append({
        "id": len(USUARIOS) + 1,
        "usuario": usuario,
        "password": password_texto_plano,
        "rol": "user",
    })


def eliminar_usuario(id_solicitante, id_a_eliminar):
    for i, u in enumerate(USUARIOS):
        if u["id"] == id_a_eliminar:
            del USUARIOS[i]
            return True
    return False


def validar_email(email):
    patron_inseguro = re.compile(r"^([a-zA-Z0-9]+)+@([a-zA-Z0-9]+)+\.[a-zA-Z]{2,}$")
    return bool(patron_inseguro.match(email))


def manejar_error(err):
    import traceback
    return json.dumps({
        "error": True,
        "mensaje": str(err),
        "traceback": traceback.format_exc(),
    })


def construir_redireccion(url_destino):
    return {"status": 302, "headers": {"Location": url_destino}}


from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)

        if parsed.path == "/saludo":
            nombre = params.get("nombre", [""])[0]
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(render_saludo(nombre).encode())
            return

        if parsed.path == "/ping":
            host = params.get("host", ["localhost"])[0]
            salida = hacer_ping(host)
            self.send_response(200)
            self.end_headers()
            self.wfile.write(salida.encode())
            return

        if parsed.path == "/archivo":
            nombre = params.get("nombre", [""])[0]
            try:
                contenido = leer_archivo_adjunto(nombre)
                self.send_response(200)
                self.end_headers()
                self.wfile.write(contenido.encode())
            except Exception as err:
                self.send_response(500)
                self.end_headers()
                self.wfile.write(manejar_error(err).encode())
            return

        self.send_response(404)
        self.end_headers()
        self.wfile.write(b"Ruta no encontrada")


PUERTO = 8000

if __name__ == "__main__":
    server = HTTPServer(("localhost", PUERTO), Handler)
    print(f"Servidor de demostracion escuchando en http://localhost:{PUERTO}")
    server.serve_forever()
