import socket
import threading
from crypto_utils import encrypt_message, decrypt_message

HOST = '127.0.0.1'
PORT = 12345


def receive_messages(client_socket: socket.socket):
    buffer = ""
    while True:
        try:
            data = client_socket.recv(4096)
            if not data:
                print("\n✗ Server disconnected")
                break

            buffer += data.decode('utf-8')

            while "\n" in buffer:
                encrypted_message, buffer = buffer.split("\n", 1)
                encrypted_message = encrypted_message.strip()
                if not encrypted_message:
                    continue

                try:
                    message = decrypt_message(encrypted_message)
                    print(f"\n{message}\nEnter message: ", end="", flush=True)
                except ValueError:
                    print("\n⚠ Received invalid encrypted message")
        except Exception:
            break


def connect_and_chat():
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        print("Connecting to server...")
        client_socket.connect((HOST, PORT))
        print(f"✓ Connected to server at {HOST}:{PORT}")
        print("Type messages to send (type 'exit' to quit)\n")

        receiver_thread = threading.Thread(
            target=receive_messages,
            args=(client_socket,),
            daemon=True
        )
        receiver_thread.start()

        while True:
            try:
                message = input("Enter message: ").strip()
                if not message:
                    print("⚠ Empty message, please try again")
                    continue

                if message.lower() == 'exit':
                    break

                encrypted_message = encrypt_message(message)
                client_socket.sendall((encrypted_message + "\n").encode('utf-8'))
                print(f"✓ Message sent (encrypted)")
            
            except UnicodeDecodeError:
                print("⚠ Invalid message format")
            except Exception as e:
                print(f"✗ Error sending message: {e}")
    
    except ConnectionRefusedError:
        print(f"✗ Failed to connect to server at {HOST}:{PORT}")
        print("Make sure the server is running!")
    except ConnectionResetError:
        print("✗ Connection to server lost")
    except KeyboardInterrupt:
        print("\n✗ Client disconnected")
    except Exception as e:
        print(f"✗ Client error: {e}")
    finally:
        client_socket.close()


if __name__ == "__main__":
    connect_and_chat()
