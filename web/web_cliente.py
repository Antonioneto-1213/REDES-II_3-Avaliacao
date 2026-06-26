import socket
import hashlib
import time
import sys
import os

# --- DNS ---
DNS_HOST      = "10.0.0.4"
DNS_PORT      = 53
DNS_TIMEOUT   = 2
DNS_TENTATIVAS = 5

def resolver_dns(dominio):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(DNS_TIMEOUT)
    for tentativa in range(1, DNS_TENTATIVAS + 1):
        try:
            inicio = time.time()
            sock.sendto(dominio.encode(), (DNS_HOST, DNS_PORT))
            ip = sock.recv(1024).decode().strip()
            tempo_dns = time.time() - inicio
            print(f"[DNS] {dominio} -> {ip} ({tempo_dns*1000:.1f}ms, tentativa {tentativa})")
            return ip, tempo_dns
        except socket.timeout:
            print(f"[DNS] Timeout tentativa {tentativa}")
    raise Exception(f"[DNS] Falha ao resolver {dominio}")

# --- HTTP ---
PORT   = 8080
BUFFER = 4096

matricula     = "20249007292"
nome          = "Antonio Francisco da Silva Neto"
X_CUSTOM_AUTH = hashlib.sha256((matricula + nome).encode()).hexdigest()

def get_http(host, arquivo, cenario, tamanho_label):
    requisicao = (
        f"GET /{arquivo} HTTP/1.1\r\n"
        f"Host: webserver.local\r\n"
        f"\r\n"
    )
    cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    cliente.connect((host, PORT))

    inicio = time.time()
    cliente.send(requisicao.encode())

    resposta = b""
    while True:
        chunk = cliente.recv(BUFFER)
        if not chunk:
            break
        resposta += chunk
    duracao = time.time() - inicio

    cliente.close()

    header, _, corpo = resposta.partition(b"\r\n\r\n")
    status = header.split(b"\r\n")[0].decode()
    print(f"[HTTP] {status} | {len(corpo)} bytes | {duracao*1000:.1f}ms")
    return duracao, len(corpo)

# --- Main ---
arquivo = sys.argv[1] if len(sys.argv) > 1 else "index.html"
cenario = sys.argv[2] if len(sys.argv) > 2 else "A"
tamanho = sys.argv[3] if len(sys.argv) > 3 else "idx"

host, tempo_dns = resolver_dns("webserver.local")
duracao_http, nbytes = get_http(host, arquivo, cenario, tamanho)

os.makedirs("logs", exist_ok=True)
with open(f"logs/http_tcp_{cenario}_{tamanho}.log", "a") as f:
    f.write(f"{tempo_dns*1000:.4f},{duracao_http*1000:.4f},{nbytes}\n")
