import socket
import sqlite3
from datetime import datetime
import sys

DB_PATH = 'messages.db'
TABLE_NAME = 'mensajes'

def setup_database():
    """Configura la base de datos y crea la tabla si no existe"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        print("Conexión a la base de datos exitosa.")
        cursor.execute(f'''
            CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                fecha_envio TEXT NOT NULL,
                ip_cliente TEXT NOT NULL
            )
        ''')
        conn.commit()
        print("Tabla de mensajes lista.")
    except sqlite3.Error as e:
        print(f"Error al conectar o crear la base de datos: {e}")
        sys.exit(1)
    finally:
        if conn:
            conn.close()

def save_message(message, ip_cliente):
    """Guarda un mensaje en la base de datos"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        fecha_envio = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute(f'''
            INSERT INTO {TABLE_NAME} (content, fecha_envio, ip_cliente)
            VALUES (?, ?, ?)
        ''', (message, fecha_envio, ip_cliente))
        conn.commit()
        print(f"Mensaje de {ip_cliente} guardado en la DB.")
        return True
    except sqlite3.Error as e:
        print(f"Error al guardar el mensaje: {e}")
        return False
    finally:
        if conn:
            conn.close()

def initialize_socket(host, port):
    """Inicializa el socket del servidor y maneja posibles errores"""
    try:
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((host, port))
        server_socket.listen(1)
        print(f"Servidor escuchando en {host}:{port}...")
        return server_socket
    except socket.error as e:
        print(f"Error al inicializar el socket: {e}")
        if 'Address already in use' in str(e):
            print("El puerto está ocupado. Intenta con otro puerto o espera unos segundos.")
        return None

def handle_client_connection(client_socket, client_address):
    """Acepta una conexión de cliente, recibe mensajes y los procesa"""
    print(f"Conexión aceptada de {client_address[0]}:{client_address[1]}")
    try:
        while True:
            data = client_socket.recv(1024).decode('utf-8')
            if not data:
                break
            
            if save_message(data, client_address[0]):
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                response = f"Mensaje recibido: {timestamp}"
                client_socket.send(response.encode('utf-8'))
    except socket.error as e:
        print(f"Error en la conexión con el cliente: {e}")
    finally:
        print(f"Conexión con {client_address[0]} cerrada.")
        client_socket.close()

def main():
    """Función principal para ejecutar el servidor"""
    HOST = 'localhost'
    PORT = 5000
    setup_database()
    server_socket = initialize_socket(HOST, PORT)
    if not server_socket:
        sys.exit(1)
    try:
        while True:
            client_socket, client_address = server_socket.accept()
            handle_client_connection(client_socket, client_address)
    except KeyboardInterrupt:
        print("\nServidor cerrado por el usuario.")
    except Exception as e:
        print(f"Ocurrió un error inesperado en el servidor: {e}")
    finally:
        if server_socket:
            server_socket.close()
            print("Servidor cerrado.")

if __name__ == "__main__":
    main()