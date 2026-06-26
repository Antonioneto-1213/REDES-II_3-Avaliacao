
import socket

tabela = {}

with open("dns/hosts.txt") as f:
    for linha in f:
        linha = linha.strip()
        if linha and not linha.startswith("#"):
            dominio, ip = linha.split()
            tabela[dominio] = ip

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("0.0.0.0", 53))

print("DNS ON")
print(f"Entradas: {tabela}")

while True:
    try:
        dados, addr = sock.recvfrom(1024)
        dominio = dados.decode().strip()
        ip = tabela.get(dominio, "NOTFOUND")
        sock.sendto(ip.encode(), addr)
        print(f"[DNS] {dominio} -> {ip} para {addr}")
    except Exception as e:
        print(f"[DNS] Erro: {e}")