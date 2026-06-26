import socket
import os
import hashlib

HOST = "0.0.0.0"
PORT = 8080

matricula     = "20249007292"
nome          = "Antonio Francisco da Silva Neto"
X_CUSTOM_AUTH = hashlib.sha256((matricula + nome).encode()).hexdigest()

CONTENT_TYPES = {
    '.html': 'text/html',
    '.txt':  'text/plain',
    '.bin':  'application/octet-stream',
}

def get_content_type(caminho):
    ext = os.path.splitext(caminho)[1].lower()
    return CONTENT_TYPES.get(ext, 'application/octet-stream')

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind((HOST, PORT))
server.listen(1)

print("Web Server ON")

while True:
    conn, addr = server.accept()
    print("Cliente conectado:", addr)

    dados = conn.recv(1024)
    requisicao = dados.decode(errors='ignore')

    linha = requisicao.split("\r\n")[0]
    arquivo = linha.split(" ")[1]
    print("Arquivo solicitado:", arquivo)

    caminho = "web" + arquivo

    try:
        with open(caminho, "rb") as f:
            pagina = f.read()

        cabecalho = (
            f"HTTP/1.1 200 OK\r\n"
            f"Content-Type: {get_content_type(caminho)}\r\n"
            f"Content-Length: {len(pagina)}\r\n"
            f"X-Custom-Auth: {X_CUSTOM_AUTH}\r\n"
            f"\r\n"
        ).encode()

        conn.send(cabecalho + pagina)
        print(f"[HTTP] 200 OK -> {arquivo} ({len(pagina)} bytes)")

    except FileNotFoundError:
        corpo = b"<h1>404 Not Found</h1>"
        resposta = (
            f"HTTP/1.1 404 Not Found\r\n"
            f"Content-Type: text/html\r\n"
            f"Content-Length: {len(corpo)}\r\n"
            f"X-Custom-Auth: {X_CUSTOM_AUTH}\r\n"
            f"\r\n"
        ).encode() + corpo

        conn.send(resposta)
        print(f"[HTTP] 404 Not Found -> {arquivo}")

    conn.close()
