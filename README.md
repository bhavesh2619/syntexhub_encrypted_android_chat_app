# Syntecxhub Encrypted Chat Application

A secure chat application with end-to-end encryption built with Python.

## Overview

This project implements a client-server encrypted chat application using cryptographic utilities to ensure secure communication between clients.

## Project Structure

- `client.py` - Client application for connecting to the chat server
- `server.py` - Server application that manages client connections
- `crypto_utils.py` - Cryptographic utilities for encrypting and decrypting messages
- `requirements.txt` - Python dependencies

## Installation

1. Clone or download this repository
2. Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Starting the Server

```bash
python server.py
```

The server will start and listen for incoming client connections.

### Connecting a Client

In another terminal, run:

```bash
python client.py
```

Follow the prompts to connect to the server and start chatting securely.

## Features

- Encrypted message transmission
- Multi-client support
- Client-server architecture
- Secure communication protocol

## Dependencies

See `requirements.txt` for the complete list of dependencies.

## License

This project is provided as-is for educational and secure communication purposes.
