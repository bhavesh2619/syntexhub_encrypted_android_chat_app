import socket
import threading
from datetime import datetime
from crypto_utils import decrypt_message, encrypt_message

HOST = '127.0.0.1'
PORT = 12345
LOG_FILE = 'chat_log.enc'

log_lock = threading.Lock()
clients_lock = threading.Lock()
clients = {}


def log_message(client_addr: str, message: str):
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    log_entry = f"[{timestamp}] {client_addr}: {message}"
    encrypted_entry = encrypt_message(log_entry)
    with log_lock:
        print(log_entry)
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(encrypted_entry + "\n")


def remove_client(client_socket: socket.socket):
    with clients_lock:
        if client_socket in clients:
            del clients[client_socket]


def broadcast_message(sender_socket: socket.socket, sender_id: str, message: str):
    payload = f"{sender_id}: {message}"
    encrypted_payload = encrypt_message(payload)
    message_bytes = (encrypted_payload + "\n").encode('utf-8')

    with clients_lock:
        recipients = [sock for sock in clients if sock != sender_socket]

    for sock in recipients:
        try:
            sock.sendall(message_bytes)
        except Exception:
            remove_client(sock)
            try:
                sock.close()
            except Exception:
                pass


def handle_client(client_socket: socket.socket, client_addr: tuple):
    client_id = f"{client_addr[0]}:{client_addr[1]}"
    print(f"✓ Client connected: {client_id}")

    with clients_lock:
        clients[client_socket] = client_id

    buffer = ""
    try:
        while True:
            data = client_socket.recv(4096)
            if not data:
                break

            buffer += data.decode('utf-8')

            while "\n" in buffer:
                encrypted_message, buffer = buffer.split("\n", 1)
                encrypted_message = encrypted_message.strip()
                if not encrypted_message:
                    continue

                try:
                    decrypted_message = decrypt_message(encrypted_message)
                    log_message(client_id, decrypted_message)
                    broadcast_message(client_socket, client_id, decrypted_message)
                except ValueError as e:
                    print(f"✗ Decryption error from {client_id}: {e}")

    except ConnectionResetError:
        print(f"✗ Client {client_id} disconnected abruptly")
    except Exception as e:
        print(f"✗ Error handling client {client_id}: {e}")
    finally:
        remove_client(client_socket)
        client_socket.close()
        print(f"✗ Client disconnected: {client_id}")


def start_server():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        server_socket.bind((HOST, PORT))
        server_socket.listen(5)
        
        print(f"╔══════════════════════════════════════╗")
        print(f"║   Encrypted Chat Server Started      ║")
        print(f"║   Listening on {HOST}:{PORT}        ║")
        print(f"╚══════════════════════════════════════╝")
        print(f"Encrypted log file: {LOG_FILE}\n")
        while True:
            try:
                client_socket, client_addr = server_socket.accept()
                client_thread = threading.Thread(
                    target=handle_client,
                    args=(client_socket, client_addr),
                    daemon=True
                )
                client_thread.start()
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"Error accepting connection: {e}")
    
    except OSError as e:
        print(f"✗ Failed to start server: {e}")
    finally:
        server_socket.close()
        print("\n✗ Server stopped")


if __name__ == "__main__":
    start_server()
