import socket
import hashlib
import struct
import time
import sys
import os

# --- DNS ---
DNS_HOST       = "10.0.0.4"
DNS_PORT       = 53
DNS_TIMEOUT    = 2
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

# --- R-UDP ---
RUDP_PORT   = 5003
BUFFER      = 1024
HEADER_SIZE = 4 + 1 + 64 + 32

matricula     = "20249007292"
nome          = "Antonio Francisco da Silva Neto"
AUTH          = hashlib.sha256((matricula + nome).encode()).hexdigest()

def calcular_checksum(dados):
    return hashlib.md5(dados).hexdigest()

def montar_pacote(seq, tipo, dados):
    header = struct.pack('!IB', seq, tipo)
    auth_b = AUTH.encode()[:64]
    cksum  = calcular_checksum(dados).encode()
    return header + auth_b + cksum + dados

def desmontar_pacote(pacote):
    seq, tipo = struct.unpack('!IB', pacote[:5])
    dados = pacote[101:]
    return seq, tipo, dados

def get_rudp(host, arquivo):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(2)
    addr = (host, RUDP_PORT)

    req     = f"GET /{arquivo} HTTP/1.1\r\nHost: webserver.local\r\n\r\n".encode()
    pkt_req = montar_pacote(0, 2, req)

    # Envia request e aguarda ACK
    for _ in range(10):
        s.sendto(pkt_req, addr)
        try:
            resp, _ = s.recvfrom(HEADER_SIZE + 200)
            seq_a, tipo_a, _ = desmontar_pacote(resp)
            if tipo_a == 1:
                break
        except socket.timeout:
            pass

    # Recebe dados
    inicio    = time.time()
    dados_rx  = b""
    esperado  = 0
    sem_dados = 0

    while True:
        try:
            pacote, _ = s.recvfrom(BUFFER + HEADER_SIZE + 200)
            seq, tipo, dados = desmontar_pacote(pacote)
            sem_dados = 0

            if tipo == 3:
                break
            if tipo == 0 and seq == esperado:
                dados_rx += dados
                ack = montar_pacote(seq, 1, b"ACK")
                s.sendto(ack, addr)
                esperado += 1
            elif tipo == 0 and seq < esperado:
                # reenvio de ACK para pacote duplicado
                ack = montar_pacote(seq, 1, b"ACK")
                s.sendto(ack, addr)
        except socket.timeout:
            sem_dados += 1
            if sem_dados >= 5:
                print(f"[HTTP/R-UDP] Timeout — encerrando recepção")
                break

    duracao = time.time() - inicio
    header, _, corpo = dados_rx.partition(b"\r\n\r\n")
    status = header.split(b"\r\n")[0].decode() if header else "???"
    print(f"[HTTP/R-UDP] {status} | {len(corpo)} bytes | {duracao*1000:.1f}ms")
    return duracao, len(corpo)

# --- Main ---
arquivo = sys.argv[1] if len(sys.argv) > 1 else "index.html"
cenario = sys.argv[2] if len(sys.argv) > 2 else "A"
tamanho = sys.argv[3] if len(sys.argv) > 3 else "idx"

host, tempo_dns = resolver_dns("webserver.local")
duracao_rudp, nbytes = get_rudp(host, arquivo)

os.makedirs("logs", exist_ok=True)
with open(f"logs/http_rudp_{cenario}_{tamanho}.log", "a") as f:
    f.write(f"{tempo_dns*1000:.4f},{duracao_rudp*1000:.4f},{nbytes}\n")