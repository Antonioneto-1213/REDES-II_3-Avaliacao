import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

colunas = ['dns_ms', 'http_ms', 'bytes']

logs = {}
for protocolo in ['tcp', 'rudp']:
    for cenario in ['A', 'B', 'C']:
        for tamanho in ['100k', '500k', '1m']:
            chave = f"{protocolo.upper()}_{cenario}_{tamanho}"
            arquivo = f"/app/logs/http_{protocolo}_{cenario}_{tamanho}.log"
            try:
                logs[chave] = pd.read_csv(arquivo, names=colunas)
            except:
                print(f"Arquivo não encontrado: {arquivo}")

# Throughput em KB/s = bytes / (http_ms / 1000) / 1024
for chave, df in logs.items():
    df['throughput'] = df['bytes'] / (df['http_ms'] / 1000) / 1024

# --- Estatísticas ---
print("=" * 70)
print("ESTATÍSTICAS DE THROUGHPUT (KB/s)")
print("=" * 70)
for chave, df in logs.items():
    t = df['throughput']
    print(f"{chave}: min={t.min():.2f} | média={t.mean():.2f} | max={t.max():.2f} | dp={t.std():.2f}")

print("\n" + "=" * 70)
print("ESTATÍSTICAS DE TEMPO HTTP (ms)")
print("=" * 70)
for chave, df in logs.items():
    t = df['http_ms']
    print(f"{chave}: min={t.min():.1f} | média={t.mean():.1f} | max={t.max():.1f} | dp={t.std():.1f}")

print("\n" + "=" * 70)
print("ESTATÍSTICAS DE TEMPO DNS (ms)")
print("=" * 70)
for chave, df in logs.items():
    t = df['dns_ms']
    print(f"{chave}: min={t.min():.2f} | média={t.mean():.2f} | max={t.max():.2f} | dp={t.std():.2f}")

# --- Gráfico 1: Throughput TCP vs R-UDP por cenário (um gráfico por tamanho) ---
tamanhos  = ['100k', '500k', '1m']
cenarios  = ['A', 'B', 'C']
labels_c  = ['A (0%/10ms)', 'B (5%/50ms)', 'C (10%/100ms)']
x         = np.arange(len(cenarios))
largura   = 0.35

fig, axes = plt.subplots(1, 3, figsize=(16, 5))
fig.suptitle('Throughput TCP vs R-UDP por Cenário e Tamanho de Arquivo', fontsize=13)

for idx, tam in enumerate(tamanhos):
    ax = axes[idx]
    tcp_med  = [logs[f'TCP_{c}_{tam}']['throughput'].mean()  for c in cenarios]
    tcp_dp   = [logs[f'TCP_{c}_{tam}']['throughput'].std()   for c in cenarios]
    rudp_med = [logs[f'RUDP_{c}_{tam}']['throughput'].mean() for c in cenarios]
    rudp_dp  = [logs[f'RUDP_{c}_{tam}']['throughput'].std()  for c in cenarios]

    ax.bar(x - largura/2, tcp_med,  largura, yerr=tcp_dp,  label='TCP',   capsize=5, color='steelblue')
    ax.bar(x + largura/2, rudp_med, largura, yerr=rudp_dp, label='R-UDP', capsize=5, color='tomato')
    ax.set_title(f'Arquivo {tam}')
    ax.set_xlabel('Cenário')
    ax.set_ylabel('Throughput (KB/s)')
    ax.set_xticks(x)
    ax.set_xticklabels(labels_c, rotation=15)
    ax.legend()
    ax.grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig('throughput_tcp_vs_rudp.png', dpi=150)
print("\nGráfico 1 salvo: throughput_tcp_vs_rudp.png")

# --- Gráfico 2: Tempo total (DNS + HTTP) TCP vs R-UDP ---
fig, axes = plt.subplots(1, 3, figsize=(16, 5))
fig.suptitle('Tempo Total (DNS + HTTP) TCP vs R-UDP por Cenário', fontsize=13)

for idx, tam in enumerate(tamanhos):
    ax = axes[idx]
    tcp_med  = [(logs[f'TCP_{c}_{tam}']['dns_ms'] + logs[f'TCP_{c}_{tam}']['http_ms']).mean()  for c in cenarios]
    tcp_dp   = [(logs[f'TCP_{c}_{tam}']['dns_ms'] + logs[f'TCP_{c}_{tam}']['http_ms']).std()   for c in cenarios]
    rudp_med = [(logs[f'RUDP_{c}_{tam}']['dns_ms'] + logs[f'RUDP_{c}_{tam}']['http_ms']).mean() for c in cenarios]
    rudp_dp  = [(logs[f'RUDP_{c}_{tam}']['dns_ms'] + logs[f'RUDP_{c}_{tam}']['http_ms']).std()  for c in cenarios]

    ax.bar(x - largura/2, tcp_med,  largura, yerr=tcp_dp,  label='TCP',   capsize=5, color='steelblue')
    ax.bar(x + largura/2, rudp_med, largura, yerr=rudp_dp, label='R-UDP', capsize=5, color='tomato')
    ax.set_title(f'Arquivo {tam}')
    ax.set_xlabel('Cenário')
    ax.set_ylabel('Tempo Total (ms)')
    ax.set_xticks(x)
    ax.set_xticklabels(labels_c, rotation=15)
    ax.legend()
    ax.grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig('tempo_total_tcp_vs_rudp.png', dpi=150)
print("Gráfico 2 salvo: tempo_total_tcp_vs_rudp.png")

# --- Gráfico 3: Tempo DNS por cenário ---
fig, ax = plt.subplots(figsize=(10, 5))
for protocolo, cor in [('TCP', 'steelblue'), ('RUDP', 'tomato')]:
    for tam, estilo in [('100k', '-'), ('500k', '--'), ('1m', ':')]:
        medias = [logs[f'{protocolo}_{c}_{tam}']['dns_ms'].mean() for c in cenarios]
        ax.plot(labels_c, medias, marker='o', linestyle=estilo, color=cor, label=f'{protocolo} {tam}')

ax.set_title('Tempo de Resolução DNS por Cenário')
ax.set_xlabel('Cenário')
ax.set_ylabel('Tempo DNS (ms)')
ax.legend(fontsize=8)
ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig('tempo_dns.png', dpi=150)
print("Gráfico 3 salvo: tempo_dns.png")

print("\nAnálise completa!")