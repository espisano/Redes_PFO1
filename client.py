import socket

def main():
    """Función principal para ejecutar el cliente"""
    HOST = 'localhost'
    PORT = 5000

    try:
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client_socket.connect((HOST, PORT))
        print(f"Conectado al servidor en {HOST}:{PORT}. Escribe 'exito' para salir.")

        while True:
            message = input("Tu mensaje > ")

            if message.lower() == 'exito':
                print("Cerrando conexión.")
                break

            client_socket.send(message.encode('utf-8'))
            
            response = client_socket.recv(1024).decode('utf-8')
            print(f"Respuesta del servidor: {response}")

    except ConnectionRefusedError:
        print(f"No se pudo conectar al servidor en {HOST}:{PORT}. Asegúrate de que el servidor está en ejecución.")
    except socket.error as e:
        print(f"Ocurrió un error de socket: {e}")
    except KeyboardInterrupt:
        print("\nCliente cerrado por el usuario.")
    finally:
        if 'client_socket' in locals():
            client_socket.close()

if __name__ == "__main__":
    main()