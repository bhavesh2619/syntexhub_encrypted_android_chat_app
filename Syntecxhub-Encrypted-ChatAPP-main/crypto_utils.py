from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
import os
import base64


def load_encryption_key() -> bytes:
    key_b64 = os.getenv('CHAT_ENCRYPTION_KEY_B64', '').strip()
    if key_b64:
        try:
            key = base64.b64decode(key_b64)
        except Exception as e:
            raise ValueError(f"Invalid CHAT_ENCRYPTION_KEY_B64: {e}")
    else:
        key_raw = os.getenv('CHAT_ENCRYPTION_KEY', '')
        if not key_raw:
            raise ValueError('Missing encryption key. Set CHAT_ENCRYPTION_KEY_B64 or CHAT_ENCRYPTION_KEY.')
        key = key_raw.encode('utf-8')

    if len(key) not in (16, 24, 32):
        raise ValueError('Invalid AES key length. Use 16, 24, or 32 bytes.')

    return key


ENCRYPTION_KEY = load_encryption_key()


def encrypt_message(message: str) -> str:
    plain_bytes = message.encode('utf-8')
    iv = os.urandom(16)
    cipher = Cipher(
        algorithms.AES(ENCRYPTION_KEY),
        modes.CBC(iv),
        backend=default_backend()
    )
    encryptor = cipher.encryptor()
    padded_message = add_pkcs7_padding(plain_bytes)
    ciphertext = encryptor.update(padded_message) + encryptor.finalize()
    encrypted_data = iv + ciphertext
    encoded = base64.b64encode(encrypted_data).decode('utf-8')
    return encoded


def decrypt_message(encrypted_message: str) -> str:
    try:
        encrypted_data = base64.b64decode(encrypted_message.encode('utf-8'))
        iv = encrypted_data[:16]
        ciphertext = encrypted_data[16:]
        cipher = Cipher(
            algorithms.AES(ENCRYPTION_KEY),
            modes.CBC(iv),
            backend=default_backend()
        )
        decryptor = cipher.decryptor()
        padded_message = decryptor.update(ciphertext) + decryptor.finalize()
        plain_message = remove_pkcs7_padding(padded_message)
        return plain_message.decode('utf-8')
    except Exception as e:
        raise ValueError(f"Decryption failed: {str(e)}")


def add_pkcs7_padding(data: bytes) -> bytes:
    padding_length = 16 - (len(data) % 16)
    padding = bytes([padding_length] * padding_length)
    return data + padding


def remove_pkcs7_padding(data: bytes) -> bytes:
    padding_length = data[-1]
    return data[:-padding_length]
