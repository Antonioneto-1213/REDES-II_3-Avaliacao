
import socket
import time

DNS_HOST = "10.0.0.4"
DNS_PORT = 53
TIMEOUT  = 2
MAX_TENTATIVAS = 5

def resolver(dominio):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(TIMEOUT)

    for tentativa in range(1, MAX_TENTATIVAS + 1):
        try:
            inicio = time.time()
            sock.sendto(dominio.encode(), (DNS_HOST, DNS_PORT))
            ip, _ = sock.recvfrom(1024)
            tempo_dns = time.time() - inicio
            ip = ip.decode().strip()
            print(f"[DNS] {dominio} -> {ip} ({tempo_dns*1000:.1f}ms, tentativa {tentativa})")
            return ip, tempo_dns
        except socket.timeout:
            print(f"[DNS] Timeout tentativa {tentativa} para {dominio}")

    raise Exception(f"[DNS] Falha ao resolver {dominio} após {MAX_TENTATIVAS} tentativas")