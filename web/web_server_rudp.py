import socket
import os
import hashlib
import struct

HOST   = '0.0.0.0'
PORT   = 5003
WWW    = '/app/web'
BUFFER = 1024

matricula     = "20249007292"
nome          = "Antonio Francisco da Silva Neto"
AUTH          = hashlib.sha256((matricula + nome).encode()).hexdigest()
X_CUSTOM_AUTH = AUTH
HEADER_SIZE   = 4 + 1 + 64 + 32

CONTENT_TYPES = {
    '.html': 'text/html',
    '.txt':  'text/plain',
    '.bin':  'application/octet-stream',
}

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

def get_content_type(caminho):
    ext = os.path.splitext(caminho)[1].lower()
    return CONTENT_TYPES.get(ext, 'application/octet-stream')

def enviar_dados_rudp(s, addr, dados_bytes):
    seq = 0
    offset = 0
    s.settimeout(2)
    while offset < len(dados_bytes):
        chunk = dados_bytes[offset:offset + BUFFER]
        pkt   = montar_pacote(seq, 0, chunk)
        tentativas = 0
        while tentativas < 15:
            s.sendto(pkt, addr)
            try:
                resp, _ = s.recvfrom(HEADER_SIZE + 200)
                seq_ack, tipo_ack, _ = desmontar_pacote(resp)
                if tipo_ack == 1 and seq_ack == seq:
                    break
            except socket.timeout:
                tentativas += 1
                print(f"[HTTP/R-UDP] Timeout ACK seq {seq}, tentativa {tentativas}")
        if tentativas >= 15:
            print(f"[HTTP/R-UDP] Desistindo do seq {seq}")
            return
        offset += len(chunk)
        seq    += 1
    pkt_fim = montar_pacote(seq, 3, b"FIM")
    for _ in range(5):
        s.sendto(pkt_fim, addr)

def iniciar():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind((HOST, PORT))
    s.settimeout(5)
    print(f"[HTTP/R-UDP] Servidor em {HOST}:{PORT}")

    while True:
        try:
            pacote, addr = s.recvfrom(BUFFER + HEADER_SIZE + 200)
            seq, tipo, dados = desmontar_pacote(pacote)

            if tipo != 2:
                continue

            request = dados.decode(errors='ignore')
            linhas  = request.split('\r\n')
            partes  = linhas[0].split() if linhas else []

            ack = montar_pacote(seq, 1, b"OK")
            s.sendto(ack, addr)

            if len(partes) < 2 or partes[0] != 'GET':
                continue

            path = partes[1]
            if path == '/':
                path = '/index.html'

            caminho = os.path.join(WWW, path.lstrip('/'))

            if os.path.isfile(caminho):
                with open(caminho, 'rb') as f:
                    corpo = f.read()
                ct     = get_content_type(caminho)
                header = (
                    f"HTTP/1.1 200 OK\r\n"
                    f"Content-Type: {ct}\r\n"
                    f"Content-Length: {len(corpo)}\r\n"
                    f"X-Custom-Auth: {X_CUSTOM_AUTH}\r\n"
                    f"\r\n"
                ).encode()
                enviar_dados_rudp(s, addr, header + corpo)
                print(f"[HTTP/R-UDP] 200 OK -> {path} ({len(corpo)} bytes)")
            else:
                corpo  = b"<h1>404 Not Found</h1>"
                header = (
                    f"HTTP/1.1 404 Not Found\r\n"
                    f"Content-Type: text/html\r\n"
                    f"Content-Length: {len(corpo)}\r\n"
                    f"X-Custom-Auth: {X_CUSTOM_AUTH}\r\n"
                    f"\r\n"
                ).encode()
                enviar_dados_rudp(s, addr, header + corpo)
                print(f"[HTTP/R-UDP] 404 -> {path}")

        except socket.timeout:
            continue
        except Exception as e:
            print(f"[HTTP/R-UDP] Erro: {e}")
            continue

while True:
    try:
        iniciar()
    except Exception as e:
        print(f"[HTTP/R-UDP] Reiniciando servidor: {e}")
